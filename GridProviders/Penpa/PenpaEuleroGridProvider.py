import json
from typing import cast

from Solvers.Board.Grid import Grid
from GridProviders.Penpa.PenpaGridProvider import PenpaGridProvider


class PenpaEuleroGridProvider(PenpaGridProvider):
    @staticmethod
    def get_grid_from_url(url: str) -> Grid[tuple[str | None, int | None]]:
        data = PenpaGridProvider.get_data_from_url(url)
        return PenpaEuleroGridProvider.get_grid_from_data(data)

    @staticmethod
    def is_eulero_url(url: str) -> bool:
        return PenpaGridProvider.has_puzzle_title(url, "Eulero")

    @staticmethod
    def get_grid_from_data(data: str) -> Grid[tuple[str | None, int | None]]:
        lines = data.splitlines()
        if not lines:
            raise ValueError("Penpa+ puzzle data is empty")

        header = lines[0].split(",")
        if len(header) < 3 or header[0] != "square":
            raise ValueError("Only square Penpa+ grids are supported")

        try:
            penpa_columns = int(header[1])
            rows_number = int(header[2])
        except ValueError as error:
            raise ValueError("Could not read grid dimensions from Penpa+ data") from error

        compact_grid = penpa_columns == rows_number
        if compact_grid:
            columns_number = penpa_columns - 1
            rows_number -= 1
        elif penpa_columns > 0 and penpa_columns % 2 == 0 and penpa_columns // 2 == rows_number:
            columns_number = penpa_columns // 2
        else:
            raise ValueError("Eulero puzzles must have a square grid")
        if columns_number <= 0 or rows_number <= 0:
            raise ValueError("Eulero Penpa+ grid dimensions must be positive")

        index_width = penpa_columns + 4
        state_line = next((line for line in lines if line.startswith("{zR:")), None)
        if state_line is None:
            raise ValueError("Could not find puzzle state in Penpa+ data")

        grid_matrix = cast(
            list[list[tuple[str | None, int | None]]],
            [[(None, None) for _ in range(columns_number)] for _ in range(rows_number)],
        )
        for index, encoded_clue in PenpaGridProvider.get_layer_entries(state_line, "zN"):
            try:
                clue_data = json.loads(encoded_clue)
                symbol = clue_data[0]
                penpa_row, penpa_column = divmod(int(index), index_width)
            except (IndexError, TypeError, ValueError, json.JSONDecodeError) as error:
                raise ValueError("Could not read a clue from Penpa+ data") from error

            row = penpa_row - 2
            cell_column = penpa_column - 2
            if compact_grid:
                column = cell_column
                is_inside_grid = 0 <= cell_column < columns_number
            else:
                column = cell_column // 2
                is_inside_grid = 0 <= cell_column < penpa_columns
            if not (0 <= row < rows_number and is_inside_grid and 0 <= column < columns_number):
                raise ValueError("An Eulero clue is outside the puzzle grid")

            if not isinstance(symbol, str) or len(symbol) not in (1, 2):
                raise ValueError("Eulero clues must contain a letter, a digit, or a letter-digit pair")

            letter, digit = grid_matrix[row][column]
            if len(symbol) == 2:
                pair_letter, pair_digit = symbol
                if not ("A" <= pair_letter <= chr(ord("A") + rows_number - 1)):
                    raise ValueError("Eulero clues must use letters and digits matching the grid size")
                if not (pair_digit.isdigit() and 1 <= int(pair_digit) <= rows_number):
                    raise ValueError("Eulero clues must use letters and digits matching the grid size")
                if letter is not None or digit is not None:
                    raise ValueError("A cell contains more than one Eulero clue for a component")
                grid_matrix[row][column] = (pair_letter, int(pair_digit))
            elif "A" <= symbol <= chr(ord("A") + rows_number - 1):
                if letter is not None:
                    raise ValueError("A cell contains more than one Eulero letter clue")
                grid_matrix[row][column] = (symbol, digit)
            elif symbol.isdigit() and 1 <= int(symbol) <= rows_number:
                if digit is not None:
                    raise ValueError("A cell contains more than one Eulero digit clue")
                grid_matrix[row][column] = (letter, int(symbol))
            else:
                raise ValueError("Eulero clues must use letters and digits matching the grid size")

        return Grid(grid_matrix)