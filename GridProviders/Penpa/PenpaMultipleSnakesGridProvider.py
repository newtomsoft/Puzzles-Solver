import base64
import json
import re
import zlib
from html.parser import HTMLParser
from urllib.parse import unquote, urljoin, urlsplit

from rebrowser_playwright.async_api import BrowserContext

from Solvers.Board.Grid import Grid
from GridProviders.PlaywrightGridProvider import PlaywrightGridProvider


class _SolveOnlineLinkParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self._active_href = None
        self._active_text = []

    def handle_starttag(self, tag: str, attrs):
        if tag == "a":
            self._active_href = dict(attrs).get("href")
            self._active_text = []

    def handle_data(self, data: str):
        if self._active_href is not None:
            self._active_text.append(data)

    def handle_endtag(self, tag: str):
        if tag == "a" and self._active_href is not None:
            self.links.append((self._active_href, " ".join(self._active_text).strip()))
            self._active_href = None


class PenpaMultipleSnakesGridProvider(PlaywrightGridProvider):
    async def scrap_grid(self, browser: BrowserContext, url: str):
        page = browser.pages[0] if browser.pages else await browser.new_page()
        await page.goto(url, wait_until="domcontentloaded", timeout=15000)

        if self._is_sorted_puzzles_url(url):
            await page.wait_for_selector("a", timeout=10000)
        html_page = await page.content()
        puzzle_url = page.url

        if self._is_sorted_puzzles_url(url):
            puzzle_url = self.get_solve_online_url(html_page, url)
            await page.goto(puzzle_url, wait_until="domcontentloaded", timeout=15000)
            puzzle_url = page.url

        return self.get_grid_from_url(puzzle_url)

    @staticmethod
    def _is_sorted_puzzles_url(url: str) -> bool:
        hostname = (urlsplit(url).hostname or "").lower()
        return hostname in {"sortedpuzzles.com", "www.sortedpuzzles.com"}

    @staticmethod
    def get_solve_online_url(html_page: str, source_url: str) -> str:
        parser = _SolveOnlineLinkParser()
        parser.feed(html_page)
        for href, text in parser.links:
            if text.casefold().startswith("solve online"):
                return urljoin(source_url, href)

        raise ValueError(f"No Solve Online link found on {source_url}")

    @staticmethod
    def get_grid_from_url(url: str) -> tuple[Grid, list[int], list[int]]:
        data = PenpaMultipleSnakesGridProvider.get_data_from_url(url)
        return PenpaMultipleSnakesGridProvider.get_grid_from_data(data)

    @staticmethod
    def get_data_from_url(url: str) -> str:
        parsed_url = urlsplit(url)
        parameters = parsed_url.fragment or parsed_url.query
        puzzle_data = dict(
            parameter.split("=", 1)
            for parameter in parameters.split("&")
            if "=" in parameter
        ).get("p")
        if not puzzle_data:
            raise ValueError("The Penpa+ URL does not contain puzzle data")

        try:
            compressed_data = base64.b64decode(unquote(puzzle_data))
            data = zlib.decompress(compressed_data, wbits=-15).decode("utf-8")
        except (ValueError, zlib.error, UnicodeDecodeError) as error:
            raise ValueError("Could not decode puzzle data from the Penpa+ URL") from error

        return data

    @staticmethod
    def has_puzzle_title(url: str, expected_title: str) -> bool:
        try:
            lines = PenpaMultipleSnakesGridProvider.get_data_from_url(url).splitlines()
        except ValueError:
            return False
        if not lines:
            return False

        title_match = re.search(r"(?:^|,)Title:\s*(.*?)(?:,Author:|,,)", lines[0])
        return title_match is not None and title_match.group(1).casefold().startswith(expected_title.casefold())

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
        for index, encoded_marker in PenpaMultipleSnakesGridProvider._layer_entries(state_line, "zY"):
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
        for index, encoded_number in PenpaMultipleSnakesGridProvider._layer_entries(state_line, "zN"):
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

    @staticmethod
    def _layer_entries(state_line: str, layer_name: str) -> list[tuple[str, str]]:
        layer_start = state_line.find(f"{layer_name}:{{")
        if layer_start < 0:
            return []

        entries_start = layer_start + len(layer_name) + 2
        layer_end = state_line.find("}", entries_start)
        if layer_end < 0:
            return []

        entries = []
        cursor = entries_start
        while cursor < layer_end:
            key_start = state_line.find('"', cursor, layer_end)
            if key_start < 0:
                break
            key_end = state_line.find('"', key_start + 1, layer_end)
            if key_end < 0:
                break

            value_start = state_line.find("[", key_end + 1, layer_end)
            if value_start < 0:
                break
            value_end = state_line.find("]", value_start + 1, layer_end)
            if value_end < 0:
                break

            entries.append((state_line[key_start + 1:key_end], state_line[value_start:value_end + 1]))
            cursor = value_end + 1

        return entries