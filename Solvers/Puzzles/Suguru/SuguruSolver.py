from ortools.sat.python import cp_model

from Solvers.Board.Grid import Grid
from Solvers.Board.Position import Position
from Solvers.Puzzles.GameSolver import GameSolver


class SuguruSolver(GameSolver):
    def __init__(self, clues_grid: Grid, regions_grid: Grid):
        super().__init__()
        self._clues_grid = clues_grid
        self._regions_grid = regions_grid
        self.rows_number = self._clues_grid.rows_number
        self.columns_number = self._clues_grid.columns_number
        if self.rows_number != self._regions_grid.rows_number or self.columns_number != self._regions_grid.columns_number:
            raise ValueError("Suguru clues and regions grids must have the same size")
        self._regions = self._regions_grid.get_regions()
        self._model = cp_model.CpModel()
        self._grid_vars: Grid | None = None
        self._previous_solution: Grid | None = None
        self._solver_initialized = False

    def _init_solver(self):
        self._grid_vars = Grid([[None for _ in range(self.columns_number)] for _ in range(self.rows_number)])
        for region_positions in self._regions.values():
            size = len(region_positions)
            if size <= 0:
                raise ValueError("Suguru regions must not be empty")
            for position in region_positions:
                self._grid_vars[position] = self._model.new_int_var(1, size, f"cell_{position.r}_{position.c}")
        self._add_constraints()
        self._solver_initialized = True

    def get_solution(self) -> Grid:
        if not self._solver_initialized:
            self._init_solver()
        self._previous_solution = self._compute_solution()
        return self._previous_solution

    def get_other_solution(self) -> Grid:
        if self._previous_solution is None or self._previous_solution.is_empty():
            return Grid.empty()
        literals = []
        for position, value in self._previous_solution:
            if value in (self.cell_empty, None, 0):
                continue
            is_different = self._model.new_bool_var(f"diff_{position.r}_{position.c}")
            self._model.add(self._grid_vars[position] != value).only_enforce_if(is_different)
            self._model.add(self._grid_vars[position] == value).only_enforce_if(is_different.negated())
            literals.append(is_different)
        if not literals:
            return Grid.empty()
        self._model.add_bool_or(literals)
        self._previous_solution = self._compute_solution()
        return self._previous_solution

    def _compute_solution(self) -> Grid:
        status = self._solver.solve(self._model)
        if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            return Grid.empty()
        return Grid([[self._solver.value(self._grid_vars[Position(r, c)]) for c in range(self.columns_number)] for r in range(self.rows_number)])

    def _add_constraints(self):
        self._add_initial_constraints()
        self._add_region_constraints()
        self._add_adjacent_different_constraints()

    def _add_initial_constraints(self):
        for position, value in self._clues_grid:
            if value in (self.cell_empty, None, 0):
                continue
            self._model.add(self._grid_vars[position] == value)

    def _add_region_constraints(self):
        for region_positions in self._regions.values():
            variables = [self._grid_vars[position] for position in region_positions]
            self._model.add_all_different(variables)

    def _add_adjacent_different_constraints(self):
        seen = set()
        for position, _ in self._clues_grid:
            for neighbor in self._clues_grid.neighbors_positions(position, mode="diagonal"):
                pair = tuple(sorted(((position.r, position.c), (neighbor.r, neighbor.c))))
                if pair in seen:
                    continue
                seen.add(pair)
                self._model.add(self._grid_vars[position] != self._grid_vars[neighbor])
