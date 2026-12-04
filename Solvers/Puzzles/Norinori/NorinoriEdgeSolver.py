from collections import defaultdict

from ortools.sat.python import cp_model

from Solvers.Board.Grid import Grid
from Solvers.Board.GridMask import resolve_outside
from Solvers.Board.Position import Position
from Solvers.Puzzles.GameSolver import GameSolver


class NorinoriEdgeSolver(GameSolver):
    """Norinori solver using one boolean variable per potential domino (edge).

    A variable y_e is true when the two cells of edge e are shaded. The model
    enforces a matching (a cell belongs to at most one domino), exactly two
    shaded cells per region, and the absence of edge-adjacent distinct dominos.
    """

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
        regions = self._grid.get_regions()

        if len(regions) == 0:
            raise ValueError("The grid must have at least one region")
        if any(len(region) == 1 for region in regions.values()):
            raise ValueError("Each region must have at least two cells")

        self._regions = {key: frozenset(position for position in region if (position.r, position.c) not in self._outside) for key, region in regions.items()}

        self._edges: list[tuple[Position, Position]] = []
        self._edges_by_cell: dict[tuple[int, int], list[int]] = defaultdict(list)
        self._build_edges()

        self._model = None
        self._edge_vars = None
        self._status = None
        self._previous_values = None
        self._hint = None

    @property
    def last_status(self) -> int | None:
        return self._status

    @property
    def dominoes_count(self) -> int:
        return len(self._edges)

    def get_solution(self, hint: Grid | None = None) -> Grid:
        return self.solve_with_status(hint)[1]

    def solve_with_status(self, hint: Grid | None = None) -> tuple[int, Grid]:
        if self._model is None:
            self._hint = hint
            self._model, self._edge_vars = self._create_model(hint)

        self._solver.parameters.max_time_in_seconds = self._time_limit
        self._status = self._solver.solve(self._model)

        if self._status not in [cp_model.OPTIMAL, cp_model.FEASIBLE]:
            self._previous_values = None
            return self._status, Grid.empty()

        self._previous_values = [self._solver.boolean_value(var) for var in self._edge_vars]
        return self._status, self._compute_solution(self._edge_vars)

    def get_other_solution(self) -> Grid:
        if self._model is None or self._previous_values is None:
            return self.get_solution()

        self._model.add_bool_or([var.negated() if value else var for var, value in zip(self._edge_vars, self._previous_values)])
        return self.solve_with_status()[1]

    def is_unique(self, time_limit: float | None = None) -> bool | None:
        """Return True if the puzzle has exactly one solution.

        Returns False when the puzzle has no solution or several solutions, and
        None when the result is unknown (timeout). A timeout is never reported
        as uniqueness.
        """
        model, edge_vars = self._create_model(self._hint)
        solver = cp_model.CpSolver()
        solver.parameters.max_time_in_seconds = self._time_limit if time_limit is None else time_limit

        status = solver.solve(model)
        if status == cp_model.INFEASIBLE:
            return False
        if status not in [cp_model.OPTIMAL, cp_model.FEASIBLE]:
            return None

        model.add_bool_or([var.negated() if solver.boolean_value(var) else var for var in edge_vars])
        status = solver.solve(model)
        if status == cp_model.INFEASIBLE:
            return True
        if status in [cp_model.OPTIMAL, cp_model.FEASIBLE]:
            return False
        return None

    def _build_edges(self) -> None:
        for r in range(self.rows_number):
            for c in range(self.columns_number):
                if (r, c) in self._outside:
                    continue
                for neighbor in (Position(r, c + 1), Position(r + 1, c)):
                    if neighbor not in self._grid or (neighbor.r, neighbor.c) in self._outside:
                        continue
                    self._add_edge(Position(r, c), neighbor)

    def _add_edge(self, first: Position, second: Position) -> None:
        index = len(self._edges)
        self._edges.append((first, second))
        self._edges_by_cell[(first.r, first.c)].append(index)
        self._edges_by_cell[(second.r, second.c)].append(index)

    def _create_model(self, hint: Grid | None = None) -> tuple[cp_model.CpModel, list]:
        model = cp_model.CpModel()
        edge_vars = [model.new_bool_var(f"edge_{first.r}_{first.c}_{second.r}_{second.c}") for first, second in self._edges]

        for edge_indexes in self._edges_by_cell.values():
            model.add(sum(edge_vars[index] for index in edge_indexes) <= 1)

        for region in self._regions.values():
            if len(region) < 2:
                model.add(False)
                continue
            model.add(sum(edge_vars[index] for position in region for index in self._edges_by_cell[(position.r, position.c)]) == 2)

        for first_index, second_index in self._adjacent_edge_pairs():
            model.add(edge_vars[first_index] + edge_vars[second_index] <= 1)

        if hint is not None:
            self._add_hint(model, edge_vars, hint)

        return model, edge_vars

    def _adjacent_edge_pairs(self) -> set[tuple[int, int]]:
        pairs: set[tuple[int, int]] = set()
        for (r, c), edge_indexes in self._edges_by_cell.items():
            for neighbor in Position(r, c).neighbors():
                if neighbor not in self._grid or (neighbor.r, neighbor.c) in self._outside:
                    continue
                for edge_index in edge_indexes:
                    for other_index in self._edges_by_cell[(neighbor.r, neighbor.c)]:
                        if edge_index >= other_index:
                            continue
                        first = self._edges[edge_index]
                        second = self._edges[other_index]
                        if first[0] in second or first[1] in second:
                            continue
                        pairs.add((edge_index, other_index))
        return pairs

    def _add_hint(self, model: cp_model.CpModel, edge_vars: list, hint: Grid) -> None:
        for edge_var, (first, second) in zip(edge_vars, self._edges):
            shaded = hint.value(first) and hint.value(second)
            model.add_hint(edge_var, 1 if shaded else 0)

    def _compute_solution(self, edge_vars: list) -> Grid:
        matrix = [[0 for _ in range(self.columns_number)] for _ in range(self.rows_number)]
        for edge_var, (first, second) in zip(edge_vars, self._edges):
            if self._solver.boolean_value(edge_var):
                matrix[first.r][first.c] = 1
                matrix[second.r][second.c] = 1
        return Grid(matrix)
