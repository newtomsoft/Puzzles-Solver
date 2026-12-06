import json

from Solvers.Board.Grid import Grid
from GridProviders.Penpa.PenpaGridProvider import PenpaGridProvider


class PenpaBricksGridProvider(PenpaGridProvider):
    @staticmethod
    def get_grid_from_url(url: str) -> Grid:
        if not PenpaBricksGridProvider.is_bricks_url(url):
            raise ValueError("The Penpa+ puzzle is not a Bricks puzzle")
        data = PenpaGridProvider.get_data_from_url(url)
        return PenpaBricksGridProvider.get_grid_from_data(data)

    @staticmethod
    def is_bricks_url(url: str) -> bool:
        return PenpaGridProvider.has_puzzle_title(url, "Bricks")

    @staticmethod
    def get_grid_from_data(data: str) -> Grid:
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

        return Grid(numbers)