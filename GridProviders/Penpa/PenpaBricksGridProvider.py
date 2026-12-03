import json
from collections import deque

from Solvers.Board.Grid import Grid
from GridProviders.Penpa.PenpaGridProvider import PenpaGridProvider


class PenpaBricksGridProvider(PenpaGridProvider):
    @staticmethod
    def get_grid_from_url(url: str) -> tuple[Grid, Grid]:
        if not PenpaBricksGridProvider.is_bricks_url(url):
            raise ValueError("The Penpa+ puzzle is not a Bricks puzzle")
        data = PenpaGridProvider.get_data_from_url(url)
        return PenpaBricksGridProvider.get_grid_from_data(data)

    @staticmethod
    def is_bricks_url(url: str) -> bool:
        return PenpaGridProvider.has_puzzle_title(url, "Bricks")

    @staticmethod
    def get_grid_from_data(data: str) -> tuple[Grid, Grid]:
        lines = data.splitlines()
        if not lines:
            raise ValueError("Penpa+ puzzle data is empty")

        header = lines[0].split(",")
        if len(header) < 3 or header[0] != "square":
            raise ValueError("Only square Penpa+ grids are supported")

        try:
            columns_number = int(header[1])
            rows_number = int(header[2])
        except ValueError as error:
            raise ValueError("Could not read grid dimensions from Penpa+ data") from error
        if columns_number <= 0 or rows_number <= 0:
            raise ValueError("Penpa+ grid dimensions must be positive")

        index_width = columns_number + 4
        state_line = next((line for line in lines if line.startswith("{zR:")), None)
        if state_line is None:
            raise ValueError("Could not find puzzle state in Penpa+ data")

        numbers = [[None for _ in range(columns_number)] for _ in range(rows_number)]
        for index, encoded_number in PenpaGridProvider.get_layer_entries(state_line, "zN"):
            try:
                value = int(json.loads(encoded_number)[0])
                row, column = divmod(int(index), index_width)
            except (IndexError, TypeError, ValueError, json.JSONDecodeError) as error:
                raise ValueError("Could not read a Bricks clue from Penpa+ data") from error

            row -= 2
            column -= 2
            if not (0 <= row < rows_number and 0 <= column < columns_number):
                raise ValueError("A Bricks clue is outside the puzzle grid")
            numbers[row][column] = value

        blocked_borders = set()
        vertex_base = index_width * index_width
        for encoded_edge, encoded_style in PenpaGridProvider.get_layer_entries(state_line, "zE"):
            try:
                if int(encoded_style) != 2:
                    continue
                first, second = (int(index) - vertex_base for index in encoded_edge.split(","))
                first_row, first_column = divmod(first, index_width)
                second_row, second_column = divmod(second, index_width)
            except (TypeError, ValueError) as error:
                raise ValueError("Could not read a brick border from Penpa+ data") from error

            if first_row == second_row and abs(first_column - second_column) == 1:
                row = first_row - 2
                column = min(first_column, second_column) - 1
                adjacent_cells = ((row, column), (row + 1, column))
            elif first_column == second_column and abs(first_row - second_row) == 1:
                row = min(first_row, second_row) - 1
                column = first_column - 2
                adjacent_cells = ((row, column), (row, column + 1))
            else:
                raise ValueError("A Bricks border must connect adjacent Penpa+ grid points")

            if all(0 <= row < rows_number and 0 <= column < columns_number for row, column in adjacent_cells):
                blocked_borders.add(tuple(sorted(adjacent_cells)))

        regions = [[-1 for _ in range(columns_number)] for _ in range(rows_number)]
        region_id = 0
        for row in range(rows_number):
            for column in range(columns_number):
                if regions[row][column] != -1:
                    continue

                queue = deque([(row, column)])
                regions[row][column] = region_id
                while queue:
                    current_row, current_column = queue.popleft()
                    for delta_row, delta_column in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        neighbor = current_row + delta_row, current_column + delta_column
                        if not (0 <= neighbor[0] < rows_number and 0 <= neighbor[1] < columns_number):
                            continue
                        border = tuple(sorted(((current_row, current_column), neighbor)))
                        if border in blocked_borders:
                            continue
                        if regions[neighbor[0]][neighbor[1]] != -1:
                            continue
                        regions[neighbor[0]][neighbor[1]] = region_id
                        queue.append(neighbor)
                region_id += 1

        return Grid(numbers), Grid(regions)