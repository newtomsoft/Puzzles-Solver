from ortools.sat.python import cp_model

from Solvers.Board.Grid import Grid
from Solvers.Board.GridMask import resolve_outside
from Solvers.Board.Position import Position
from Solvers.Puzzles.GameSolver import GameSolver


class NorinoriSolver(GameSolver):
    def __init__(
        self,
        grid: Grid,
        outside: set[tuple[int, int]] | frozenset[tuple[int, int]] | None = None,
        clues_grid: Grid | None = None,
        time_limit: float = 10.0,
    ):
        super().__init__()
        self._grid = grid
        self.rows_number = self._grid.rows_number
        self.columns_number = self._grid.columns_number
        self._time_limit = time_limit

        self._outside = resolve_outside(clues_grid, outside)
        self._regions = self._grid.get_regions()

        if len(self._regions) == 0:
            raise ValueError("The grid must have at least one region")
        if any(len(region) == 1 for region in self._regions.values()):
            raise ValueError("Each region must have at least two cells")

        self._model = None
        self._grid_vars = None
        self._status = None

    @property
    def last_status(self) -> int | None:
        return self._status

    def get_solution(self) -> Grid:
        return self.solve_with_status()[1]

    def solve_with_status(self) -> tuple[int, Grid]:
        if self._model is None:
            self._model, self._grid_vars = self._create_model()

        self._solver.parameters.max_time_in_seconds = self._time_limit
        self._status = self._solver.solve(self._model)

        if self._status not in [cp_model.OPTIMAL, cp_model.FEASIBLE]:
            return self._status, Grid.empty()

        return self._status, self._compute_solution(self._grid_vars)

    def get_other_solution(self) -> Grid:
        if self._status not in [cp_model.OPTIMAL, cp_model.FEASIBLE]:
            return self.get_solution()

        current_vars = []
        for r in range(self.rows_number):
            for c in range(self.columns_number):
                var = self._grid_vars[r][c]
                if self._solver.boolean_value(var):
                    current_vars.append(var.negated())
                else:
                    current_vars.append(var)
        self._model.add_bool_or(current_vars)

        return self.solve_with_status()[1]

    def is_unique(self, time_limit: float | None = None) -> bool | None:
        """Return True if the puzzle has exactly one solution.

        Returns False when the puzzle has no solution or several solutions, and
        None when the result is unknown (timeout). A timeout is never reported
        as uniqueness.
        """
        model, grid_vars = self._create_model()
        solver = cp_model.CpSolver()
        solver.parameters.max_time_in_seconds = self._time_limit if time_limit is None else time_limit

        status = solver.solve(model)
        if status == cp_model.INFEASIBLE:
            return False
        if status not in [cp_model.OPTIMAL, cp_model.FEASIBLE]:
            return None

        model.add_bool_or([var.negated() if solver.boolean_value(var) else var for row in grid_vars for var in row])
        status = solver.solve(model)
        if status == cp_model.INFEASIBLE:
            return True
        if status in [cp_model.OPTIMAL, cp_model.FEASIBLE]:
            return False
        return None

    def _create_model(self) -> tuple[cp_model.CpModel, list]:
        model = cp_model.CpModel()
        grid_vars = [[model.new_bool_var(f"grid_{r}_{c}") for c in range(self.columns_number)] for r in range(self.rows_number)]
        self._add_constraints(model, grid_vars)
        return model, grid_vars

    def _compute_solution(self, grid_vars: list) -> Grid:
        grid = Grid([[self._solver.boolean_value(grid_vars[i][j]) for j in range(self.columns_number)] for i in range(self.rows_number)])
        return grid

    def queen(self, position):
        return self._grid_vars[position.r][position.c]

    def _add_constraints(self, model, grid_vars):
        self._add_constraint_dominoes(model, grid_vars)
        self._add_constraint_regions(model, grid_vars)

    def _add_constraint_dominoes(self, model, grid_vars):
        for r in range(self.rows_number):
            for c in range(self.columns_number):
                if (r, c) in self._outside:
                    model.add(grid_vars[r][c] == 0)
                    continue
                p = Position(r, c)
                neighbors = self._grid.neighbors_positions(p)
                neighbor_vars = [grid_vars[n.r][n.c] for n in neighbors if (n.r, n.c) not in self._outside]
                model.add(sum(neighbor_vars) == 1).only_enforce_if(grid_vars[r][c])

    def _add_constraint_regions(self, model, grid_vars):
        for region in self._regions.values():
            positions = [position for position in region if (position.r, position.c) not in self._outside]
            if len(positions) < 2:
                model.add(False)
                continue
            model.add(sum([grid_vars[position.r][position.c] for position in positions]) == 2)
