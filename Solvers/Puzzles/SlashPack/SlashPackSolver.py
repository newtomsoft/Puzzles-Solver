from collections import Counter
from enum import IntEnum

from ortools.sat.python import cp_model

from Solvers.Board.Grid import Grid
from Solvers.Board.Position import Position
from Solvers.Puzzles.GameSolver import GameSolver


class SlashPackCellType(IntEnum):
    NONE = 0
    BACKSLASH = 1
    SLASH = 2


class SlashPackSolver(GameSolver):
    """Slash Pack solver.

    Each cell is either empty, split by a '\\' diagonal, or split by a '/'
    diagonal. A diagonal is a wall, so the board is partitioned into regions
    made of the half-cells (or whole cells) on the same side of the walls.

    The model labels each side of every cell with a region number. Two sides
    separated by an open grid edge share the same region, which is enforced by
    using one label variable per grid edge. Around a cell, the four side labels
    must be either all equal (no slash), equal in (top, right)/(bottom, left)
    pairs (backslash), or equal in (top, left)/(bottom, right) pairs (slash).
    A flow per region then guarantees that each region is connected, and clue
    counts guarantee that every region contains exactly one of each value.
    """

    cell_unknown = '?'

    def __init__(self, grid: Grid):
        super().__init__()
        self._grid = grid
        self._rows = grid.rows_number
        self._columns = grid.columns_number
        self._numbers, self._unknown_positions = self._parse_grid()
        self._unknown_positions_set = set(self._unknown_positions)
        self._values = sorted(set(self._numbers.values()))
        self._regions_number = self._compute_regions_number()
        self._anchor_positions = self._select_anchor_positions()
        self._positions = list(grid.get_positions())

        self._model = cp_model.CpModel()
        self._previous_solution = Grid.empty()
        self._build_model()

    def _parse_grid(self) -> tuple[dict[Position, int], list[Position]]:
        numbers: dict[Position, int] = {}
        unknown_positions: list[Position] = []
        for position, value in self._grid:
            if value is None:
                continue
            if isinstance(value, str) and value.strip() == self.cell_unknown:
                unknown_positions.append(position)
                continue
            if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
                raise ValueError(f'Invalid value at {position}: {value!r}')
            numbers[position] = value
        if not numbers:
            raise ValueError('The grid must contain at least one number')
        return numbers, unknown_positions

    def _compute_regions_number(self) -> int:
        counts = Counter(self._numbers.values())
        if not self._unknown_positions:
            distinct_counts = set(counts.values())
            if len(distinct_counts) != 1:
                raise ValueError('Each number must appear the same number of times')
            return distinct_counts.pop()

        total_values = len(self._numbers) + len(self._unknown_positions)
        if total_values % len(self._values) != 0:
            raise ValueError('Question marks do not match the number counts')
        regions_number = total_values // len(self._values)
        if any(count > regions_number for count in counts.values()):
            raise ValueError('Question marks do not match the number counts')
        return regions_number

    def _select_anchor_positions(self) -> list[Position]:
        counts = Counter(self._numbers.values())
        max_count = max(counts.values())
        anchor_value = min(value for value, count in counts.items() if count == max_count)
        return sorted((position for position, value in self._numbers.items() if value == anchor_value), key=lambda position: (position.r, position.c))

    def _build_model(self) -> None:
        self._create_edge_variables()
        self._create_cell_variables()
        self._add_state_constraints()
        self._fix_anchor_labels()
        self._add_dead_end_constraints()
        self._add_number_constraints()
        self._add_connectivity_constraints()

    def _create_label_vars(self, name: str) -> list[cp_model.IntVar]:
        label_vars = [self._model.new_bool_var(f'{name}_{i}') for i in range(self._regions_number)]
        self._model.add_exactly_one(label_vars)
        return label_vars

    def _create_edge_variables(self) -> None:
        self._horizontal_edges = [[self._create_label_vars(f'h_{r}_{c}') for c in range(self._columns - 1)] for r in range(self._rows)]
        self._vertical_edges = [[self._create_label_vars(f'v_{r}_{c}') for c in range(self._columns)] for r in range(self._rows - 1)]
        self._top_edges = [self._create_label_vars(f'top_{c}') for c in range(self._columns)]
        self._bottom_edges = [self._create_label_vars(f'bottom_{c}') for c in range(self._columns)]
        self._left_edges = [self._create_label_vars(f'left_{r}') for r in range(self._rows)]
        self._right_edges = [self._create_label_vars(f'right_{r}') for r in range(self._rows)]

    def _cell_side_vars(self, position: Position) -> tuple[list[cp_model.IntVar], list[cp_model.IntVar], list[cp_model.IntVar], list[cp_model.IntVar]]:
        r, c = position.r, position.c
        top = self._top_edges[c] if r == 0 else self._vertical_edges[r - 1][c]
        bottom = self._bottom_edges[c] if r == self._rows - 1 else self._vertical_edges[r][c]
        left = self._left_edges[r] if c == 0 else self._horizontal_edges[r][c - 1]
        right = self._right_edges[r] if c == self._columns - 1 else self._horizontal_edges[r][c]
        return top, bottom, left, right

    def _label(self, edge_vars: list[cp_model.IntVar]) -> cp_model.LinearExpr:
        return sum(i * edge_vars[i] for i in range(self._regions_number))

    def _create_cell_variables(self) -> None:
        self._state_vars: dict[Position, list[cp_model.IntVar]] = {}
        self._in_label_vars: dict[Position, list[cp_model.IntVar]] = {}
        for position in self._positions:
            r, c = position.r, position.c
            state_vars = [self._model.new_bool_var(f'state_{r}_{c}_{state}') for state in range(3)]
            self._model.add_exactly_one(state_vars)
            if position in self._numbers or position in self._unknown_positions_set:
                self._model.add(state_vars[SlashPackCellType.NONE] == 1)
            self._state_vars[position] = state_vars

            in_label_vars = []
            for label in range(self._regions_number):
                in_label = self._model.new_bool_var(f'in_{r}_{c}_{label}')
                self._model.add_max_equality(in_label, [side[label] for side in self._cell_side_vars(position)])
                in_label_vars.append(in_label)
            self._in_label_vars[position] = in_label_vars
            self._model.add(sum(in_label_vars) == 1 + state_vars[SlashPackCellType.BACKSLASH] + state_vars[SlashPackCellType.SLASH])

    def _add_state_constraints(self) -> None:
        for position, state_vars in self._state_vars.items():
            top, bottom, left, right = self._cell_side_vars(position)
            top_label, bottom_label, left_label, right_label = self._label(top), self._label(bottom), self._label(left), self._label(right)

            self._model.add(top_label == bottom_label).only_enforce_if(state_vars[SlashPackCellType.NONE])
            self._model.add(top_label == left_label).only_enforce_if(state_vars[SlashPackCellType.NONE])
            self._model.add(top_label == right_label).only_enforce_if(state_vars[SlashPackCellType.NONE])

            self._model.add(top_label == right_label).only_enforce_if(state_vars[SlashPackCellType.BACKSLASH])
            self._model.add(bottom_label == left_label).only_enforce_if(state_vars[SlashPackCellType.BACKSLASH])
            self._model.add(top_label != bottom_label).only_enforce_if(state_vars[SlashPackCellType.BACKSLASH])

            self._model.add(top_label == left_label).only_enforce_if(state_vars[SlashPackCellType.SLASH])
            self._model.add(bottom_label == right_label).only_enforce_if(state_vars[SlashPackCellType.SLASH])
            self._model.add(top_label != bottom_label).only_enforce_if(state_vars[SlashPackCellType.SLASH])

    def _fix_anchor_labels(self) -> None:
        for label, position in enumerate(self._anchor_positions[:self._regions_number]):
            for side in self._cell_side_vars(position):
                self._model.add(side[label] == 1)

    def _add_dead_end_constraints(self) -> None:
        for r in range(1, self._rows):
            for c in range(1, self._columns):
                slashes = [
                    self._state_vars[Position(r - 1, c - 1)][SlashPackCellType.BACKSLASH],
                    self._state_vars[Position(r - 1, c)][SlashPackCellType.SLASH],
                    self._state_vars[Position(r, c - 1)][SlashPackCellType.SLASH],
                    self._state_vars[Position(r, c)][SlashPackCellType.BACKSLASH],
                ]
                self._model.add(sum(slashes) != 1)

    def _add_number_constraints(self) -> None:
        self._assign_vars: dict[tuple[Position, int, int], cp_model.IntVar] = {}
        for label in range(self._regions_number):
            for value in self._values:
                terms = [self._in_label_vars[position][label] for position, number in self._numbers.items() if number == value]
                for position in self._unknown_positions:
                    assign = self._model.new_bool_var(f'assign_{position.r}_{position.c}_{label}_{value}')
                    self._model.add(assign <= self._in_label_vars[position][label])
                    self._assign_vars[(position, label, value)] = assign
                    terms.append(assign)
                self._model.add(sum(terms) == 1)

        for position in self._unknown_positions:
            assignments = [self._assign_vars[(position, label, value)] for label in range(self._regions_number) for value in self._values]
            self._model.add_exactly_one(assignments)

    def _add_connectivity_constraints(self) -> None:
        cells_number = self._rows * self._columns
        arcs = []
        for r in range(self._rows):
            for c in range(self._columns):
                position = Position(r, c)
                if c + 1 < self._columns:
                    edge_vars = self._horizontal_edges[r][c]
                    arcs.append((position, Position(r, c + 1), edge_vars))
                    arcs.append((Position(r, c + 1), position, edge_vars))
                if r + 1 < self._rows:
                    edge_vars = self._vertical_edges[r][c]
                    arcs.append((position, Position(r + 1, c), edge_vars))
                    arcs.append((Position(r + 1, c), position, edge_vars))

        fully_anchored = len(self._anchor_positions) == self._regions_number
        for label in range(self._regions_number):
            outgoing = {position: [] for position in self._positions}
            incoming = {position: [] for position in self._positions}
            for index, (source, destination, edge_vars) in enumerate(arcs):
                flow = self._model.new_int_var(0, cells_number, f'flow_{label}_{index}')
                self._model.add(flow == 0).only_enforce_if(edge_vars[label].Not())
                outgoing[source].append(flow)
                incoming[destination].append(flow)

            if fully_anchored:
                anchor = self._anchor_positions[label]
                for position in self._positions:
                    if position == anchor:
                        supply = sum(self._in_label_vars[other][label] for other in self._positions if other != anchor)
                    else:
                        supply = -self._in_label_vars[position][label]
                    self._model.add(sum(outgoing[position]) - sum(incoming[position]) == supply)
            else:
                roots = [self._model.new_bool_var(f'root_{label}_{position.r}_{position.c}') for position in self._positions]
                self._model.add_exactly_one(roots)
                source_flows = []
                for position, root in zip(self._positions, roots):
                    source_flow = self._model.new_int_var(0, cells_number, f'source_{label}_{position.r}_{position.c}')
                    self._model.add(source_flow <= cells_number * root)
                    self._model.add(root <= self._in_label_vars[position][label])
                    self._model.add(sum(incoming[position]) + source_flow - sum(outgoing[position]) == self._in_label_vars[position][label])
                    source_flows.append(source_flow)
                self._model.add(sum(source_flows) == sum(self._in_label_vars[position][label] for position in self._positions))

    def get_solution(self) -> Grid:
        status = self._solver.solve(self._model)
        if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            self._previous_solution = self._build_solution_grid()
            return self._previous_solution

        self._previous_solution = Grid.empty()
        return Grid.empty()

    def get_other_solution(self) -> Grid:
        if self._previous_solution.is_empty():
            return Grid.empty()

        literals = [self._state_vars[position][int(value)].Not() for position, value in self._previous_solution]
        self._model.add_bool_or(literals)
        return self.get_solution()

    def _build_solution_grid(self) -> Grid:
        matrix = [[SlashPackCellType.NONE for _ in range(self._columns)] for _ in range(self._rows)]
        for position, state_vars in self._state_vars.items():
            if self._solver.value(state_vars[SlashPackCellType.BACKSLASH]):
                matrix[position.r][position.c] = SlashPackCellType.BACKSLASH
            elif self._solver.value(state_vars[SlashPackCellType.SLASH]):
                matrix[position.r][position.c] = SlashPackCellType.SLASH
        return Grid(matrix)
