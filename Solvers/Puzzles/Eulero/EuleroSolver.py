from ortools.sat.python import cp_model

from Solvers.Board.Grid import Grid
from Solvers.Puzzles.GameSolver import GameSolver


class EuleroSolver(GameSolver):
    def __init__(self, grid: Grid[tuple[str | None, int | None]]):
        super().__init__()
        self._grid = grid
        self.size = grid.rows_number
        if self.size == 0 or grid.columns_number != self.size or any(len(row) != self.size for row in grid.matrix):
            raise ValueError("The grid must be a non-empty square")

        self._validate_clues()
        self._model = None
        self._letter_vars = None
        self._digit_vars = None
        self._pair_vars = None
        self._previous_solution_grid: Grid[tuple[str, int]] | None = None

    def _validate_clues(self) -> None:
        last_letter = chr(ord("A") + self.size - 1)
        for clue in self._grid.values:
            if not isinstance(clue, tuple) or len(clue) != 2:
                raise ValueError("Each Eulero clue must be a (letter, digit) pair")

            letter, digit = clue
            if letter is not None and (
                not isinstance(letter, str) or len(letter) != 1 or not "A" <= letter <= last_letter
            ):
                raise ValueError("Eulero letters must match the grid size")
            if digit is not None and (
                not isinstance(digit, int) or isinstance(digit, bool) or not 1 <= digit <= self.size
            ):
                raise ValueError("Eulero digits must match the grid size")

    def _init_solver(self) -> None:
        self._model = cp_model.CpModel()
        self._letter_vars = {}
        self._digit_vars = {}
        self._pair_vars = {}

        for r in range(self.size):
            for c in range(self.size):
                self._letter_vars[(r, c)] = self._model.new_int_var(0, self.size - 1, f"letter_{r}_{c}")
                self._digit_vars[(r, c)] = self._model.new_int_var(1, self.size, f"digit_{r}_{c}")
                self._pair_vars[(r, c)] = self._model.new_int_var(0, self.size * self.size - 1, f"pair_{r}_{c}")
                self._model.add(
                    self._pair_vars[(r, c)]
                    == self._letter_vars[(r, c)] * self.size + self._digit_vars[(r, c)] - 1
                )

        self._add_clue_constraints()
        self._add_latin_square_constraints()
        self._model.add_all_different(self._pair_vars.values())

    def _add_clue_constraints(self) -> None:
        for position, (letter, digit) in self._grid:
            if letter is not None:
                self._model.add(self._letter_vars[(position.r, position.c)] == ord(letter) - ord("A"))
            if digit is not None:
                self._model.add(self._digit_vars[(position.r, position.c)] == digit)

    def _add_latin_square_constraints(self) -> None:
        for index in range(self.size):
            self._model.add_all_different([self._letter_vars[(index, c)] for c in range(self.size)])
            self._model.add_all_different([self._letter_vars[(r, index)] for r in range(self.size)])
            self._model.add_all_different([self._digit_vars[(index, c)] for c in range(self.size)])
            self._model.add_all_different([self._digit_vars[(r, index)] for r in range(self.size)])

    def get_solution(self) -> Grid[tuple[str, int]]:
        if self._model is None:
            self._init_solver()

        status = self._solver.solve(self._model)
        if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            return Grid.empty()

        solution = Grid([
            [
                (
                    chr(ord("A") + self._solver.value(self._letter_vars[(r, c)])),
                    self._solver.value(self._digit_vars[(r, c)]),
                )
                for c in range(self.size)
            ]
            for r in range(self.size)
        ])
        self._previous_solution_grid = solution
        return solution

    def get_other_solution(self) -> Grid[tuple[str, int]]:
        if self._previous_solution_grid is None or self._model is None:
            return Grid.empty()

        different_pairs = []
        for r in range(self.size):
            for c in range(self.size):
                letter, digit = self._previous_solution_grid.value(r, c)
                pair_value = (ord(letter) - ord("A")) * self.size + digit - 1
                is_different = self._model.new_bool_var(f"different_pair_{r}_{c}")
                self._model.add(self._pair_vars[(r, c)] != pair_value).only_enforce_if(is_different)
                self._model.add(self._pair_vars[(r, c)] == pair_value).only_enforce_if(is_different.negated())
                different_pairs.append(is_different)

        self._model.add_bool_or(different_pairs)
        return self.get_solution()