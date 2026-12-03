from ortools.sat.python import cp_model

from Solvers.Board.Grid import Grid
from Solvers.Puzzles.GameSolver import GameSolver


class BricksSolver(GameSolver):
    def __init__(self, numbers_grid: Grid, regions_grid: Grid):
        super().__init__()
        if numbers_grid.rows_number != numbers_grid.columns_number:
            raise ValueError("The grid must be square")
        if (numbers_grid.rows_number, numbers_grid.columns_number) != (regions_grid.rows_number, regions_grid.columns_number):
            raise ValueError("The number and region grids must have the same dimensions")

        self._numbers_grid = numbers_grid
        self._regions = regions_grid.get_regions()
        self.size = numbers_grid.rows_number
        self._model = cp_model.CpModel()
        self._grid_vars = Grid([
            [self._model.new_int_var(1, self.size, f"cell_{r}_{c}") for c in range(self.size)]
            for r in range(self.size)
        ])
        self._parity_vars = Grid([
            [self._model.new_int_var(0, 1, f"parity_{r}_{c}") for c in range(self.size)]
            for r in range(self.size)
        ])
        self._previous_solution: Grid | None = None

        self._add_constraints()

    def get_solution(self) -> Grid:
        solution = self._compute_solution()
        self._previous_solution = solution
        return solution

    def get_other_solution(self) -> Grid:
        if self._previous_solution is None:
            return self.get_solution()
        if self._previous_solution.is_empty():
            return Grid.empty()

        different_cells = []
        for r in range(self.size):
            for c in range(self.size):
                previous_value = self._previous_solution[r, c]
                cell = self._grid_vars[r, c]
                different = self._model.new_bool_var(f"different_{r}_{c}")
                self._model.add(cell != previous_value).only_enforce_if(different)
                self._model.add(cell == previous_value).only_enforce_if(different.negated())
                different_cells.append(different)
        self._model.add_bool_or(different_cells)

        solution = self._compute_solution()
        self._previous_solution = solution
        return solution

    def _add_constraints(self):
        for r in range(self.size):
            self._model.add_all_different([self._grid_vars[r, c] for c in range(self.size)])
        for c in range(self.size):
            self._model.add_all_different([self._grid_vars[r, c] for r in range(self.size)])

        for position, value in self._numbers_grid:
            if value is None:
                continue
            if not isinstance(value, int) or not 1 <= value <= self.size:
                raise ValueError(f"Invalid given value at {position}: {value}")
            self._model.add(self._grid_vars[position] == value)

        for r in range(self.size):
            for c in range(self.size):
                self._model.add_modulo_equality(self._parity_vars[r, c], self._grid_vars[r, c], 2)

        for region in self._regions.values():
            if len(region) == 1:
                continue
            if len(region) != 2:
                raise ValueError("Each brick must contain exactly two cells")
            first, second = region
            if abs(first.r - second.r) + abs(first.c - second.c) != 1:
                raise ValueError("Each brick must consist of two orthogonally adjacent cells")
            self._model.add(self._parity_vars[first] != self._parity_vars[second])

    def _compute_solution(self) -> Grid:
        status = self._solver.solve(self._model)
        if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            return Grid.empty()
        return Grid([
            [self._solver.value(self._grid_vars[r, c]) for c in range(self.size)]
            for r in range(self.size)
        ])