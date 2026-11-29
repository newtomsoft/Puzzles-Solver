import json

from Solvers.Board.Grid import Grid
from GridProviders.Penpa.PenpaMultipleSnakesGridProvider import PenpaMultipleSnakesGridProvider


class PenpaTripodSudokuGridProvider(PenpaMultipleSnakesGridProvider):
    @staticmethod
    def get_grid_from_url(url: str) -> tuple[Grid, list[tuple[int, int]]]:
        data = PenpaMultipleSnakesGridProvider.get_data_from_url(url)
        return PenpaTripodSudokuGridProvider.get_grid_from_data(data)

    @staticmethod
    def is_tripod_sudoku_url(url: str) -> bool:
        return PenpaMultipleSnakesGridProvider.has_puzzle_title(url, "Tripod Sudoku")

    @staticmethod
    def get_grid_from_data(data: str) -> tuple[Grid, list[tuple[int, int]]]:
        lines = data.splitlines()
        if not lines:
            raise ValueError("Penpa+ puzzle data is empty")

        header = lines[0].split(",")
        if len(header) < 3 or header[0] != "square":
            raise ValueError("Only square Penpa+ grids are supported")

        size = int(header[1])
        index_width = int(header[1]) + 4
        state_line = next((line for line in lines if line.startswith("{zR:")), None)
        if state_line is None:
            raise ValueError("Could not find puzzle state in Penpa+ data")

        grid_matrix = [[-1 for _ in range(size)] for _ in range(size)]
        for index, encoded_number in PenpaTripodSudokuGridProvider._layer_entries(state_line, "zN"):
            number_data = json.loads(encoded_number)
            row, column = divmod(int(index), index_width)
            row -= 2
            column -= 2
            if not (0 <= row < size and 0 <= column < size):
                continue
            grid_matrix[row][column] = int(number_data[0])

        vertex_base = index_width * index_width
        tripod_points = []
        for index, encoded_marker in PenpaTripodSudokuGridProvider._layer_entries(state_line, "zY"):
            marker = json.loads(encoded_marker)
            if len(marker) < 2 or not str(marker[1]).startswith("circle_"):
                continue

            relative_index = int(index) - vertex_base
            if relative_index < 0:
                continue
            row, column = divmod(relative_index, index_width)
            row -= 1
            column -= 1
            if not (0 <= row <= size and 0 <= column <= size):
                raise ValueError("A tripod point is outside the puzzle grid")
            tripod_points.append((row, column))

        return Grid(grid_matrix), tripod_points
