import json

from rebrowser_playwright.async_api import BrowserContext

from Solvers.Board.Grid import Grid
from GridProviders.Penpa.PenpaMultipleSnakesGridProvider import PenpaMultipleSnakesGridProvider
from GridProviders.PlaywrightGridProvider import PlaywrightGridProvider


class PenpaLinesweeperGridProvider(PlaywrightGridProvider):
    async def scrap_grid(self, browser: BrowserContext, url: str) -> Grid:
        return self.get_grid_from_url(url)

    @staticmethod
    def get_grid_from_url(url: str) -> Grid:
        data = PenpaMultipleSnakesGridProvider.get_data_from_url(url)
        return PenpaLinesweeperGridProvider.get_grid_from_data(data)

    @staticmethod
    def is_linesweeper_url(url: str) -> bool:
        return PenpaMultipleSnakesGridProvider.has_puzzle_title(url, "Linesweeper")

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

        grid_matrix = [[-1 for _ in range(columns_number)] for _ in range(rows_number)]
        for index, encoded_number in PenpaMultipleSnakesGridProvider.get_layer_entries(state_line, "zN"):
            try:
                value = int(json.loads(encoded_number)[0])
                row, column = divmod(int(index), index_width)
            except (IndexError, TypeError, ValueError):
                continue

            row -= 2
            column -= 2
            if 0 <= row < rows_number and 0 <= column < columns_number:
                grid_matrix[row][column] = value

        return Grid(grid_matrix)