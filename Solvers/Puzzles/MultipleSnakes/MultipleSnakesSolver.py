from ortools.sat.python import cp_model

from Solvers.Board.Grid import Grid
from Solvers.Puzzles.GameSolver import GameSolver


class MultipleSnakesSolver(GameSolver):
    def __init__(self, grid: Grid, row_sums: list[int], column_sums: list[int]):
        super().__init__()
        self._grid = grid
        self._row_sums = row_sums
        self._column_sums = column_sums
        self.rows_number = grid.rows_number
        self.columns_number = grid.columns_number
        self._endpoint_positions = [(position.r, position.c) for position, value in grid if value == 1]

        if len(row_sums) != self.rows_number or len(column_sums) != self.columns_number:
            raise ValueError("Row and column sums must match the grid dimensions")
        if len(self._endpoint_positions) < 2 or len(self._endpoint_positions) % 2:
            raise ValueError("Multiple Snakes requires an even number of at least two endpoints")

        self._snake_count = len(self._endpoint_positions) // 2
        self._model = cp_model.CpModel()
        self._grid_vars: Grid | None = None
        self._snake_vars: list[list[list[cp_model.IntVar]]] = []
        self._previous_solution: Grid | None = None
        self._constraints_added = False

    def get_solution(self) -> Grid:
        if not self._constraints_added:
            self._add_constraints()
            self._constraints_added = True

        solution = self._compute_solution()
        self._previous_solution = solution
        return solution

    def get_other_solution(self) -> Grid:
        if self._previous_solution is None or self._previous_solution.is_empty():
            return Grid.empty()

        grid_vars = self._grid_vars
        assert grid_vars is not None
        different_cells = [
            1 - grid_vars[position] if value else grid_vars[position]
            for position, value in self._previous_solution
        ]
        self._model.add(sum(different_cells) >= 1)
        solution = self._compute_solution()
        self._previous_solution = solution
        return solution

    def _compute_solution(self) -> Grid:
        grid_vars = self._grid_vars
        if grid_vars is None:
            return Grid.empty()

        status = self._solver.solve(self._model)
        if status not in (cp_model.FEASIBLE, cp_model.OPTIMAL):
            return Grid.empty()

        return Grid([
            [self._solver.value(grid_vars[r, c]) for c in range(self.columns_number)]
            for r in range(self.rows_number)
        ])

    def _add_constraints(self):
        self._grid_vars = Grid([
            [self._model.new_bool_var(f"cell_{r}_{c}") for c in range(self.columns_number)]
            for r in range(self.rows_number)
        ])
        self._snake_vars = [
            [
                [self._model.new_bool_var(f"snake_{snake}_{r}_{c}") for c in range(self.columns_number)]
                for r in range(self.rows_number)
            ]
            for snake in range(self._snake_count)
        ]

        self._add_cell_assignment_constraints()
        self._add_row_and_column_sum_constraints()
        self._add_non_touching_constraints()
        self._add_diagonal_touching_constraints()
        self._add_path_constraints()

    def _add_cell_assignment_constraints(self):
        grid_vars = self._grid_vars
        assert grid_vars is not None
        for r in range(self.rows_number):
            for c in range(self.columns_number):
                cell_snakes = [self._snake_vars[snake][r][c] for snake in range(self._snake_count)]
                self._model.add(sum(cell_snakes) <= 1)
                self._model.add(grid_vars[r, c] == sum(cell_snakes))

                if (r, c) in self._endpoint_positions:
                    self._model.add(sum(cell_snakes) == 1)

        first_endpoint_r, first_endpoint_c = self._endpoint_positions[0]
        self._model.add(self._snake_vars[0][first_endpoint_r][first_endpoint_c] == 1)

        for snake in range(self._snake_count):
            self._model.add(sum(self._snake_vars[snake][r][c] for r, c in self._endpoint_positions) == 2)

    def _add_row_and_column_sum_constraints(self):
        grid_vars = self._grid_vars
        assert grid_vars is not None
        for r, row_sum in enumerate(self._row_sums):
            if row_sum >= 0:
                self._model.add(sum(grid_vars[r, c] for c in range(self.columns_number)) == row_sum)

        for c, column_sum in enumerate(self._column_sums):
            if column_sum >= 0:
                self._model.add(sum(grid_vars[r, c] for r in range(self.rows_number)) == column_sum)

    def _add_non_touching_constraints(self):
        for r in range(self.rows_number):
            for c in range(self.columns_number):
                if r + 1 < self.rows_number:
                    for dc in (-1, 1):
                        nc = c + dc
                        if 0 <= nc < self.columns_number:
                            for snake in range(self._snake_count):
                                for other_snake in range(self._snake_count):
                                    if snake != other_snake:
                                        self._model.add(
                                            self._snake_vars[snake][r][c] + self._snake_vars[other_snake][r + 1][nc] <= 1
                                        )

                for nr, nc in ((r + 1, c), (r, c + 1)):
                    if nr >= self.rows_number or nc >= self.columns_number:
                        continue
                    for snake in range(self._snake_count):
                        for other_snake in range(self._snake_count):
                            if snake != other_snake:
                                self._model.add(
                                    self._snake_vars[snake][r][c] + self._snake_vars[other_snake][nr][nc] <= 1
                                )

    def _add_diagonal_touching_constraints(self):
        grid_vars = self._grid_vars
        assert grid_vars is not None
        for r in range(self.rows_number - 1):
            for c in range(self.columns_number - 1):
                top_left = grid_vars[r][c]
                top_right = grid_vars[r][c + 1]
                bottom_left = grid_vars[r + 1][c]
                bottom_right = grid_vars[r + 1][c + 1]
                self._model.add(top_left + bottom_right <= 1 + top_right + bottom_left)
                self._model.add(top_right + bottom_left <= 1 + top_left + bottom_right)

    def _add_path_constraints(self):
        endpoint_set = set(self._endpoint_positions)

        for snake in range(self._snake_count):
            root_vars = {
                position: self._model.new_bool_var(f"root_{snake}_{position[0]}_{position[1]}")
                for position in self._endpoint_positions
            }
            self._model.add(sum(root_vars.values()) == 1)

            order_vars = [
                [self._model.new_int_var(0, self.rows_number * self.columns_number - 1, f"order_{snake}_{r}_{c}")
                 for c in range(self.columns_number)]
                for r in range(self.rows_number)
            ]

            for r in range(self.rows_number):
                for c in range(self.columns_number):
                    cell = self._snake_vars[snake][r][c]
                    neighbors = [
                        (nr, nc)
                        for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1))
                        if 0 <= nr < self.rows_number and 0 <= nc < self.columns_number
                    ]
                    neighbor_count = sum(self._snake_vars[snake][nr][nc] for nr, nc in neighbors)
                    required_degree = 1 if (r, c) in endpoint_set else 2
                    self._model.add(neighbor_count == required_degree).only_enforce_if(cell)

                    parent_vars = []
                    for nr, nc in neighbors:
                        parent = self._model.new_bool_var(f"parent_{snake}_{r}_{c}_{nr}_{nc}")
                        self._model.add(parent <= cell)
                        self._model.add(parent <= self._snake_vars[snake][nr][nc])
                        self._model.add(order_vars[r][c] == order_vars[nr][nc] + 1).only_enforce_if(parent)
                        parent_vars.append(parent)

                    root = root_vars.get((r, c), 0)
                    if (r, c) in endpoint_set:
                        self._model.add(root <= cell)
                        self._model.add(order_vars[r][c] == 0).only_enforce_if(root)

                    self._model.add(sum(parent_vars) == cell - root)