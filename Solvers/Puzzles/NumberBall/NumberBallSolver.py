from ortools.sat.python import cp_model

from Solvers.Board.Grid import Grid
from Solvers.Puzzles.GameSolver import GameSolver


class NumberBallSolver(GameSolver):
    cell_empty = None
    cell_circle = 'O'
    cell_cross = 'X'

    def __init__(self, grid: Grid, max_number: int):
        super().__init__()
        self._grid = grid
        if self._grid.is_empty():
            raise ValueError("The grid must not be empty")
        if self._grid.rows_number != self._grid.columns_number:
            raise ValueError("The grid must be square")
        self.rows_number = self._grid.rows_number
        self.columns_number = self._grid.columns_number
        if not isinstance(max_number, int) or isinstance(max_number, bool) or max_number < 1 or max_number > self.rows_number:
            raise ValueError(f"max_number must be an integer between 1 and {self.rows_number}")
        self._max_number = max_number

        self._model = cp_model.CpModel()
        self._x: dict[tuple[int, int, int], cp_model.IntVar] = {}
        self._previous_solution: Grid | None = None
        self._solver_initialized = False

    def get_solution(self) -> Grid:
        if not self._solver_initialized:
            self._init_solver()
            self._solver_initialized = True

        status = self._solver.solve(self._model)
        if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            solution = self._build_solution()
            self._previous_solution = solution
            return solution

        empty_solution = Grid.empty()
        self._previous_solution = empty_solution
        return empty_solution

    def get_other_solution(self) -> Grid:
        if self._previous_solution is None:
            return self.get_solution()
        if self._previous_solution.is_empty():
            return Grid.empty()

        self._exclude_solution(self._previous_solution)
        return self.get_solution()

    def _init_solver(self):
        self._init_variables()
        self._add_constraints()

    def _init_variables(self):
        for r in range(self.rows_number):
            for c in range(self.columns_number):
                for k in range(1, self._max_number + 1):
                    self._x[(r, c, k)] = self._model.new_bool_var(f"x_{r}_{c}_{k}")

    def _add_constraints(self):
        self._add_cell_constraints()
        self._add_row_and_column_constraints()

    def _add_cell_constraints(self):
        for position, value in self._grid:
            r, c = position.r, position.c
            cell_vars = [self._x[(r, c, k)] for k in range(1, self._max_number + 1)]

            if value == self.cell_empty:
                self._model.add(sum(cell_vars) <= 1)
            elif value == self.cell_circle:
                self._model.add(sum(cell_vars) == 1)
            elif value == self.cell_cross:
                self._model.add(sum(cell_vars) == 0)
            elif isinstance(value, int) and not isinstance(value, bool):
                if value < 1 or value > self._max_number:
                    raise ValueError(f"Clue at {position} has value {value}, expected between 1 and {self._max_number}")
                self._model.add(sum(cell_vars) == 1)
                self._model.add(self._x[(r, c, value)] == 1)
            else:
                raise ValueError(f"Unsupported cell value {value!r} at {position}")

    def _add_row_and_column_constraints(self):
        for k in range(1, self._max_number + 1):
            for r in range(self.rows_number):
                self._model.add(sum(self._x[(r, c, k)] for c in range(self.columns_number)) == 1)
            for c in range(self.columns_number):
                self._model.add(sum(self._x[(r, c, k)] for r in range(self.rows_number)) == 1)

    def _exclude_solution(self, solution: Grid):
        placed_vars = [
            self._x[(position.r, position.c, value)].negated()
            for position, value in solution
            if value != self.cell_empty
        ]
        if placed_vars:
            self._model.add_bool_or(placed_vars)

    def _build_solution(self) -> Grid:
        matrix = [[self.cell_empty for _ in range(self.columns_number)] for _ in range(self.rows_number)]
        for r in range(self.rows_number):
            for c in range(self.columns_number):
                for k in range(1, self._max_number + 1):
                    if self._solver.value(self._x[(r, c, k)]):
                        matrix[r][c] = k
                        break
        return Grid(matrix)
