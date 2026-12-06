import json
from typing import cast

from Solvers.Board.Grid import Grid
from GridProviders.Penpa.PenpaGridProvider import PenpaGridProvider


class PenpaSashikazuneGridProvider(PenpaGridProvider):
    @staticmethod
    def get_grid_from_url(url: str) -> Grid[int | None]:
        if not PenpaSashikazuneGridProvider.is_sashikazune_url(url):
            raise ValueError("The Penpa+ puzzle is not a Sashikazune puzzle")
        data = PenpaGridProvider.get_data_from_url(url)
        return PenpaSashikazuneGridProvider.get_grid_from_data(data)

    @staticmethod
    def is_sashikazune_url(url: str) -> bool:
        return PenpaGridProvider.has_puzzle_title(url, "Sashikazune")

    @staticmethod
    def get_grid_from_data(data: str) -> Grid[int | None]:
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

        grid_matrix = cast(
            list[list[int | None]],
            [[None for _ in range(columns_number)] for _ in range(rows_number)],
        )
        for index, encoded_number in PenpaGridProvider.get_layer_entries(state_line, "zN"):
            try:
                value = int(json.loads(encoded_number)[0])
                row, column = divmod(int(index), index_width)
            except (IndexError, TypeError, ValueError, json.JSONDecodeError) as error:
                raise ValueError("Could not read a Sashikazune clue from Penpa+ data") from error

            row -= 2
            column -= 2
            if not (0 <= row < rows_number and 0 <= column < columns_number):
                raise ValueError("A Sashikazune clue is outside the puzzle grid")
            grid_matrix[row][column] = value

        return Grid(grid_matrix)