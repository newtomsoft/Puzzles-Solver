import json

from Solvers.Board.Grid import Grid
from GridProviders.Penpa.PenpaGridProvider import PenpaGridProvider


class PenpaMultipleSnakesGridProvider(PenpaGridProvider):
    @staticmethod
    def get_grid_from_url(url: str) -> tuple[Grid, list[int], list[int]]:
        data = PenpaMultipleSnakesGridProvider.get_data_from_url(url)
        return PenpaMultipleSnakesGridProvider.get_grid_from_data(data)

    @staticmethod
    def is_multiple_snakes_url(url: str) -> bool:
        return PenpaMultipleSnakesGridProvider.has_puzzle_title(url, "Multiple Snakes")

    @staticmethod
    def get_grid_from_data(data: str) -> tuple[Grid, list[int], list[int]]:
        lines = data.splitlines()
        if not lines:
            raise ValueError("Penpa+ puzzle data is empty")

        header = lines[0].split(",")
        if len(header) < 3 or header[0] != "square":
            raise ValueError("Only square Penpa+ grids are supported")

        columns_number = int(header[1]) - 1
        rows_number = int(header[2]) - 1
        index_width = int(header[1]) + 4
        state_line = next((line for line in lines if line.startswith("{zR:")), None)
        if state_line is None:
            raise ValueError("Could not find puzzle state in Penpa+ data")

        grid_matrix = [[0 for _ in range(columns_number)] for _ in range(rows_number)]
        endpoint_positions = []
        for index, encoded_marker in PenpaMultipleSnakesGridProvider.get_layer_entries(state_line, "zY"):
            marker = json.loads(encoded_marker)
            if len(marker) < 2 or not str(marker[1]).startswith("circle_"):
                continue

            row, column = divmod(int(index), index_width)
            row -= 2
            column -= 2
            if not (0 <= row < rows_number and 0 <= column < columns_number):
                raise ValueError("A snake endpoint is outside the puzzle grid")
            grid_matrix[row][column] = 1
            endpoint_positions.append((row, column))

        if len(endpoint_positions) < 2 or len(endpoint_positions) % 2:
            raise ValueError("Multiple Snakes requires an even number of at least two endpoints")

        row_sums = [-1 for _ in range(rows_number)]
        column_sums = [-1 for _ in range(columns_number)]
        for index, encoded_number in PenpaMultipleSnakesGridProvider.get_layer_entries(state_line, "zN"):
            number_data = json.loads(encoded_number)
            try:
                value = int(number_data[0])
            except (IndexError, TypeError, ValueError):
                continue

            row, column = divmod(int(index), index_width)
            if 2 <= row < rows_number + 2 and column in (1, columns_number + 2):
                row_sums[row - 2] = value
            elif 2 <= column < columns_number + 2 and row in (1, rows_number + 2):
                column_sums[column - 2] = value

        return Grid(grid_matrix), row_sums, column_sums
