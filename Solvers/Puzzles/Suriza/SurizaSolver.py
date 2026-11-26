from copy import deepcopy

from ortools.sat.python import cp_model

from Solvers.Board.Direction import Direction
from Solvers.Board.Grid import Grid
from Solvers.Board.Island import Island
from Solvers.Board.IslandsGrid import IslandGrid
from Solvers.Board.Position import Position
from Solvers.Puzzles.GameSolver import GameSolver


class SurizaSolver(GameSolver):
    def __init__(self, grid: Grid):
        super().__init__()
        self.input_grid = grid
        self._island_grid: IslandGrid | None = None
        self._init_island_grid()
        self._model = cp_model.CpModel()
        self._island_bridges: dict[Position, dict[Direction, cp_model.IntVar]] = {}
        self._previous_solution: IslandGrid | None = None

    def _init_island_grid(self):
        self._island_grid = IslandGrid([[Island(Position(r, c), 2) for c in range(self.input_grid.columns_number + 1)] for r in range(self.input_grid.rows_number + 1)])

    def _init_solver(self):
        self._island_bridges = {island.position: {direction: self._model.new_int_var(0, 1, f"{island.position}_{direction}") for direction in Direction.orthogonal_directions()} for island in self._island_grid.islands.values()}
        self._add_constraints()

    def get_solution(self) -> IslandGrid:
        if not self._model.proto.constraints:
            self._init_solver()

        status = self._solver.solve(self._model)
        if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            return IslandGrid.empty()

        solution = self._extract_solution()
        self._previous_solution = solution
        return solution

    def _extract_solution(self) -> IslandGrid:
        solution = deepcopy(self._island_grid)
        for position, direction_bridges in self._island_bridges.items():
            island = solution[position]
            for direction, bridges in direction_bridges.items():
                if position.after(direction) not in self._island_bridges:
                    continue
                bridges_number = self._solver.value(bridges)
                if bridges_number > 0:
                    island.set_bridge_to_position(
                        island.direction_position_bridges[direction][0], bridges_number
                    )
                else:
                    island.direction_position_bridges.pop(direction, None)
            island.set_bridges_count_according_to_directions_bridges()
        return solution

    def get_other_solution(self) -> IslandGrid:
        if self._previous_solution is None:
            return self.get_solution()

        not_all_equal = []
        weighted_differences = []
        for island in self._previous_solution.islands.values():
            position_index = island.position.r * self._island_grid.columns_number + island.position.c
            for direction, (_, value) in island.direction_position_bridges.items():
                different = self._model.new_bool_var(f"other_diff_{island.position}_{direction}")
                self._model.add(self._island_bridges[island.position][direction] != value).only_enforce_if(different)
                self._model.add(self._island_bridges[island.position][direction] == value).only_enforce_if(different.negated())
                not_all_equal.append(different)
                weighted_differences.append(position_index * different)

        self._model.add_bool_or(not_all_equal)
        self._model.minimize(sum(weighted_differences))
        return self.get_solution()

    def _add_constraints(self):
        self._add_initial_constraints()
        self._add_opposite_bridges_constraints()
        self._add_bridges_sum_constraints()
        self._add_numbers_constraints()
        self._add_circuit_constraint()

    def _add_initial_constraints(self):
        for col in range(self._island_grid.columns_number):
            self._model.add(self._island_bridges[Position(0, col)][Direction.up()] == 0)
            self._model.add(self._island_bridges[Position(self._island_grid.rows_number - 1, col)][Direction.down()] == 0)

        for row in range(self._island_grid.rows_number):
            self._model.add(self._island_bridges[Position(row, self._island_grid.columns_number - 1)][Direction.right()] == 0)
            self._model.add(self._island_bridges[Position(row, 0)][Direction.left()] == 0)

    def _add_opposite_bridges_constraints(self):
        for island in self._island_grid.islands.values():
            for direction in [Direction.right(), Direction.down(), Direction.left(), Direction.up()]:
                if island.direction_position_bridges.get(direction) is not None:
                    self._model.add(self._island_bridges[island.position][direction] == self._island_bridges[island.direction_position_bridges[direction][0]][direction.opposite])
                else:
                    self._model.add(self._island_bridges[island.position][direction] == 0)

    def _add_bridges_sum_constraints(self):
        for island in self._island_grid.islands.values():
            bridge_sum = sum(self._island_bridges[island.position][direction] for direction in Direction.orthogonal_directions())
            is_sum_0 = self._model.new_bool_var(f"is_sum_0_{island.position}")
            is_sum_2 = self._model.new_bool_var(f"is_sum_2_{island.position}")

            self._model.add_bool_or([is_sum_0, is_sum_2])
            self._model.add(bridge_sum == 0).only_enforce_if(is_sum_0)
            self._model.add(bridge_sum != 0).only_enforce_if(is_sum_0.negated())
            self._model.add(bridge_sum == 2).only_enforce_if(is_sum_2)
            self._model.add(bridge_sum != 2).only_enforce_if(is_sum_2.negated())

    def _add_numbers_constraints(self):
        for position, number in [(position, number) for position, number in self.input_grid if number != ' ']:
            up_left_corner = self._island_bridges[position][Direction.down()]
            down_left_corner = self._island_bridges[position.down][Direction.right()]
            down_right_corner = self._island_bridges[position.down_right][Direction.up()]
            up_right_corner = self._island_bridges[position.right][Direction.left()]
            self._model.add(up_left_corner + down_left_corner + down_right_corner + up_right_corner == number)

    def _add_circuit_constraint(self):
        columns = self._island_grid.columns_number
        arcs = []
        for position, direction_bridges in self._island_bridges.items():
            u = position.r * columns + position.c
            topology = self._island_grid[position].direction_position_bridges
            for direction in (Direction.right(), Direction.down()):
                if direction not in topology:
                    continue
                neighbour = topology[direction][0]
                v = neighbour.r * columns + neighbour.c
                bridge = direction_bridges[direction]
                arc_uv = self._model.new_bool_var(f"arc_{u}_{v}")
                arc_vu = self._model.new_bool_var(f"arc_{v}_{u}")
                self._model.add(arc_uv + arc_vu == bridge)
                arcs.append((u, v, arc_uv))
                arcs.append((v, u, arc_vu))

            bridge_sum = sum(direction_bridges.values())
            inactive = self._model.new_bool_var(f"inactive_{u}")
            self._model.add(bridge_sum == 0).only_enforce_if(inactive)
            self._model.add(bridge_sum == 2).only_enforce_if(inactive.Not())
            arcs.append((u, u, inactive))

        if arcs:
            self._model.add_circuit(arcs)
