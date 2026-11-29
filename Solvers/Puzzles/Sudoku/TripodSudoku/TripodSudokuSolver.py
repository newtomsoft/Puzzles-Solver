from collections.abc import Iterable

from ortools.sat.python import cp_model

from Solvers.Board.Grid import Grid
from Solvers.Board.Position import Position
from Solvers.Puzzles.Sudoku.SudokuBaseSolver import SudokuBaseSolver


class TripodSudokuSolver(SudokuBaseSolver):
    def __init__(self, grid: Grid, tripod_points: Iterable[tuple[int, int] | Position]):
        super().__init__(grid)
        self._tripod_points = self._normalize_points(tripod_points)
        self._validate_points()
        self._region_vars: Grid[cp_model.IntVar] | None = None
        self._same_region_vars: dict[tuple[Position, Position], cp_model.IntVar] | None = None

    @staticmethod
    def _normalize_points(points: Iterable[tuple[int, int] | Position]) -> set[tuple[int, int]]:
        normalized = set()
        for point in points:
            if isinstance(point, Position):
                normalized.add((point.r, point.c))
            else:
                row, column = point
                normalized.add((row, column))
        return normalized

    def _validate_points(self):
        corners = {
            (0, 0),
            (0, self.columns_number),
            (self.rows_number, 0),
            (self.rows_number, self.columns_number),
        }
        for row, column in self._tripod_points:
            if not (0 <= row <= self.rows_number and 0 <= column <= self.columns_number):
                raise ValueError("Tripod points must be grid vertices")
            if (row, column) in corners:
                raise ValueError("A tripod point cannot be a grid corner")

    # noinspection PyMethodOverriding
    def get_solution(self) -> tuple[Grid, set[frozenset[Position]]]:
        solution = super().get_solution()
        if solution.is_empty():
            return solution, set()
        return solution, self._region_walls()

    def get_other_solution(self) -> tuple[Grid, set[frozenset[Position]]]:
        solution = super().get_other_solution()
        if solution.is_empty():
            return solution, set()
        return solution, self._region_walls()

    def _region_walls(self) -> set[frozenset[Position]]:
        same_region_vars = self._get_same_region_vars()
        return {
            frozenset((first, second))
            for (first, second), same in same_region_vars.items()
            if not self._solver.value(same)
        }

    def _get_region_vars(self) -> Grid[cp_model.IntVar]:
        if self._region_vars is None:
            raise RuntimeError("Region variables have not been initialized")
        return self._region_vars

    def _get_same_region_vars(self) -> dict[tuple[Position, Position], cp_model.IntVar]:
        if self._same_region_vars is None:
            raise RuntimeError("Same-region variables have not been initialized")
        return self._same_region_vars

    def _add_specific_constraints(self):
        size = self.rows_number
        cells = [Position(r, c) for r in range(size) for c in range(size)]
        region_vars = Grid(
            [[self._model.new_int_var(0, size - 1, f"region_{r}_{c}") for c in range(size)] for r in range(size)]
        )
        self._region_vars = region_vars
        self._model.add(region_vars[Position(0, 0)] == 0)

        self._same_region_vars = self._add_same_region_variables()
        region_at = self._add_region_membership_variables(cells)
        self._add_region_digit_constraints(cells, region_at)
        self._add_region_connectivity_constraints(cells, region_at)
        self._add_tripod_constraints()

    def _add_same_region_variables(self) -> dict[tuple[Position, Position], cp_model.IntVar]:
        size = self.rows_number
        region_vars = self._get_region_vars()
        same_region = {}
        for r in range(size):
            for c in range(size):
                for dr, dc in ((1, 0), (0, 1)):
                    nr, nc = r + dr, c + dc
                    if nr >= size or nc >= size:
                        continue
                    first, second = Position(r, c), Position(nr, nc)
                    same = self._model.new_bool_var(f"same_region_{r}_{c}_{nr}_{nc}")
                    self._model.add(region_vars[first] == region_vars[second]).only_enforce_if(same)
                    self._model.add(region_vars[first] != region_vars[second]).only_enforce_if(same.negated())
                    same_region[(first, second)] = same
        return same_region

    def _is_same_region(self, first: Position, second: Position) -> cp_model.IntVar:
        key = (first, second)
        same_region_vars = self._get_same_region_vars()
        if key in same_region_vars:
            return same_region_vars[key]
        return same_region_vars[(second, first)]

    def _add_region_membership_variables(self, cells: list[Position]) -> dict[tuple[int, Position], cp_model.IntVar]:
        size = self.rows_number
        region_vars = self._get_region_vars()
        region_at = {}
        for cell in cells:
            in_region = []
            for region in range(size):
                literal = self._model.new_bool_var(f"in_region_{region}_{cell.r}_{cell.c}")
                self._model.add(region_vars[cell] == region).only_enforce_if(literal)
                in_region.append(literal)
                region_at[(region, cell)] = literal
            self._model.add_exactly_one(in_region)
        return region_at

    def _add_region_digit_constraints(self, cells: list[Position], region_at: dict[tuple[int, Position], cp_model.IntVar]):
        size = self.rows_number
        value_at = {}
        for cell in cells:
            has_value = []
            for value in range(1, size + 1):
                literal = self._model.new_bool_var(f"has_value_{value}_{cell.r}_{cell.c}")
                self._model.add(self._grid_vars[cell] == value).only_enforce_if(literal)
                has_value.append(literal)
                value_at[(value, cell)] = literal
            self._model.add_exactly_one(has_value)

        for region in range(size):
            for value in range(1, size + 1):
                members = []
                for cell in cells:
                    both = self._model.new_bool_var(
                        f"region_{region}_value_{value}_{cell.r}_{cell.c}"
                    )
                    self._model.add_bool_and([region_at[(region, cell)], value_at[(value, cell)]]).only_enforce_if(both)
                    self._model.add_bool_or(
                        [region_at[(region, cell)].negated(), value_at[(value, cell)].negated()]
                    ).only_enforce_if(both.negated())
                    members.append(both)
                self._model.add_exactly_one(members)

    def _add_region_connectivity_constraints(self, cells: list[Position], region_at: dict[tuple[int, Position], cp_model.IntVar]):
        size = self.rows_number
        rank = Grid(
            [[self._model.new_int_var(0, size - 1, f"rank_{r}_{c}") for c in range(size)] for r in range(size)]
        )
        roots = {}
        for region in range(size):
            region_roots = []
            for cell in cells:
                root = self._model.new_bool_var(f"root_{region}_{cell.r}_{cell.c}")
                self._model.add(rank[cell] == 0).only_enforce_if(root)
                self._model.add_bool_or([region_at[(region, cell)]]).only_enforce_if(root)
                region_roots.append(root)
                roots[(region, cell)] = root
            self._model.add_exactly_one(region_roots)

        for cell in cells:
            neighbors = [
                Position(cell.r + dr, cell.c + dc)
                for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1))
                if 0 <= cell.r + dr < size and 0 <= cell.c + dc < size
            ]
            for region in range(size):
                parents = []
                for neighbor in neighbors:
                    parent = self._model.new_bool_var(
                        f"parent_{region}_{cell.r}_{cell.c}_{neighbor.r}_{neighbor.c}"
                    )
                    self._model.add_bool_or([region_at[(region, neighbor)]]).only_enforce_if(parent)
                    self._model.add(rank[neighbor] < rank[cell]).only_enforce_if(parent)
                    parents.append(parent)
                self._model.add_bool_or(parents).only_enforce_if(
                    [region_at[(region, cell)], roots[(region, cell)].negated()]
                )

    def _add_tripod_constraints(self):
        size = self.rows_number
        for vertex_r in range(size + 1):
            for vertex_c in range(size + 1):
                borders = []
                if vertex_c > 0:
                    borders.append(self._border(Position(vertex_r - 1, vertex_c - 1), Position(vertex_r, vertex_c - 1)))
                if vertex_c < size:
                    borders.append(self._border(Position(vertex_r - 1, vertex_c), Position(vertex_r, vertex_c)))
                if vertex_r > 0:
                    borders.append(self._border(Position(vertex_r - 1, vertex_c - 1), Position(vertex_r - 1, vertex_c)))
                if vertex_r < size:
                    borders.append(self._border(Position(vertex_r, vertex_c - 1), Position(vertex_r, vertex_c)))
                if (vertex_r, vertex_c) in self._tripod_points:
                    self._model.add(sum(borders) == 3)
                else:
                    self._model.add(sum(borders) <= 2)

    def _border(self, first: Position, second: Position) -> cp_model.LiteralT | int:
        in_grid = [
            cell
            for cell in (first, second)
            if 0 <= cell.r < self.rows_number and 0 <= cell.c < self.columns_number
        ]
        if len(in_grid) == 2:
            return self._is_same_region(*in_grid).negated()
        return 1
