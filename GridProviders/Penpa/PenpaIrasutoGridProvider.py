import json
from typing import cast

from Solvers.Board.Grid import Grid
from Solvers.Puzzles.Irasuto.IrasutoSolver import IrasutoSolver
from GridProviders.Penpa.PenpaGridProvider import PenpaGridProvider


class PenpaIrasutoGridProvider(PenpaGridProvider):
    black_surface_styles = {1, 4}

    @staticmethod
    def get_grid_from_url(url: str) -> tuple[Grid, Grid]:
        if not PenpaIrasutoGridProvider.is_irasuto_url(url):
            raise ValueError("The Penpa+ puzzle is not an Irasuto puzzle")
        data = PenpaGridProvider.get_data_from_url(url)
        return PenpaIrasutoGridProvider.get_grid_from_data(data)

    @staticmethod
    def is_irasuto_url(url: str) -> bool:
        return (
            PenpaGridProvider.has_puzzle_title(url, "Irasuto")
            or PenpaGridProvider.has_puzzle_title(url, "Illustration")
        )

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

        number_matrix = cast(
            list[list[int | None]],
            [[None for _ in range(columns_number)] for _ in range(rows_number)],
        )
        color_matrix: list[list[str]] = [
            [IrasutoSolver.white for _ in range(columns_number)]
            for _ in range(rows_number)
        ]

        for index, encoded_number in PenpaGridProvider.get_layer_entries(state_line, "zN"):
            try:
                value = int(json.loads(encoded_number)[0])
                row, column = divmod(int(index), index_width)
            except (IndexError, TypeError, ValueError, json.JSONDecodeError) as error:
                raise ValueError("Could not read an Irasuto clue from Penpa+ data") from error

            row -= 2
            column -= 2
            if not (0 <= row < rows_number and 0 <= column < columns_number):
                raise ValueError("An Irasuto clue is outside the puzzle grid")
            number_matrix[row][column] = value

        for index, encoded_style in PenpaGridProvider.get_layer_entries(state_line, "zS"):
            try:
                style = json.loads(encoded_style)
                if isinstance(style, list):
                    style = style[0]
                style = int(style)
                row, column = divmod(int(index), index_width)
            except (IndexError, TypeError, ValueError, json.JSONDecodeError) as error:
                raise ValueError("Could not read a colored cell from Penpa+ data") from error

            row -= 2
            column -= 2
            if not (0 <= row < rows_number and 0 <= column < columns_number):
                raise ValueError("A colored Irasuto cell is outside the puzzle grid")
            if style in PenpaIrasutoGridProvider.black_surface_styles:
                color_matrix[row][column] = IrasutoSolver.black

        return Grid(number_matrix), Grid(color_matrix)
