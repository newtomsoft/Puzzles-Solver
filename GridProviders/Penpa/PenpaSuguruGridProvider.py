import json
from typing import cast

from Solvers.Board.Grid import Grid
from GridProviders.Penpa.PenpaGridProvider import PenpaGridProvider


class PenpaSuguruGridProvider(PenpaGridProvider):
    @staticmethod
    def get_grid_from_url(url: str) -> tuple[Grid[int | None], Grid[int]]:
        if not PenpaSuguruGridProvider.is_suguru_url(url):
            raise ValueError("The Penpa+ puzzle is not a Suguru puzzle")
        data = PenpaGridProvider.get_data_from_url(url)
        return PenpaSuguruGridProvider.get_grid_from_data(data)

    @staticmethod
    def is_suguru_url(url: str) -> bool:
        return PenpaGridProvider.has_puzzle_title(url, "Suguru")

    @staticmethod
    def get_grid_from_data(data: str) -> tuple[Grid[int | None], Grid[int]]:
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

        clues = cast(list[list[int | None]], [[None for _ in range(columns_number)] for _ in range(rows_number)])
        for index, encoded_clue in PenpaGridProvider.get_layer_entries(state_line, "zN"):
            try:
                value = int(json.loads(encoded_clue)[0])
                row, column = divmod(int(index), index_width)
            except (IndexError, TypeError, ValueError, json.JSONDecodeError) as error:
                raise ValueError("Could not read a Suguru clue from Penpa+ data") from error

            row -= 2
            column -= 2
            if not (0 <= row < rows_number and 0 <= column < columns_number):
                raise ValueError("A Suguru clue is outside the puzzle grid")
            if clues[row][column] is not None:
                raise ValueError("A cell contains more than one Suguru clue")
            clues[row][column] = value

        vertex_offset = index_width * (rows_number + 4)
        vertex_count = index_width * (rows_number + 4)
        blocked_boundaries = set()
        for encoded_edge, _ in PenpaGridProvider.get_layer_entries(state_line, "zE"):
            endpoints = encoded_edge.split(",")
            if len(endpoints) != 2:
                continue

            try:
                first, second = (int(endpoint) - vertex_offset for endpoint in endpoints)
            except ValueError as error:
                raise ValueError("Could not read a Suguru region boundary from Penpa+ data") from error

            if not (0 <= first < vertex_count and 0 <= second < vertex_count):
                continue

            first_row, first_column = divmod(first, index_width)
            second_row, second_column = divmod(second, index_width)
            if first_row == second_row and abs(first_column - second_column) == 1:
                row = first_row - 2
                column = min(first_column, second_column) - 1
                if 0 <= row < rows_number - 1 and 0 <= column < columns_number:
                    blocked_boundaries.add(frozenset(((row, column), (row + 1, column))))
            elif first_column == second_column and abs(first_row - second_row) == 1:
                row = min(first_row, second_row) - 1
                column = first_column - 2
                if 0 <= row < rows_number and 0 <= column < columns_number - 1:
                    blocked_boundaries.add(frozenset(((row, column), (row, column + 1))))

        regions = [[-1 for _ in range(columns_number)] for _ in range(rows_number)]
        region_id = 0
        for row in range(rows_number):
            for column in range(columns_number):
                if regions[row][column] != -1:
                    continue

                regions[row][column] = region_id
                pending = [(row, column)]
                while pending:
                    current_row, current_column = pending.pop()
                    for neighbor_row, neighbor_column in (
                        (current_row - 1, current_column),
                        (current_row + 1, current_column),
                        (current_row, current_column - 1),
                        (current_row, current_column + 1),
                    ):
                        if not (
                            0 <= neighbor_row < rows_number
                            and 0 <= neighbor_column < columns_number
                        ):
                            continue

                        boundary = frozenset(((current_row, current_column), (neighbor_row, neighbor_column)))
                        if regions[neighbor_row][neighbor_column] == -1 and boundary not in blocked_boundaries:
                            regions[neighbor_row][neighbor_column] = region_id
                            pending.append((neighbor_row, neighbor_column))
                region_id += 1

        return Grid(clues), Grid(regions)