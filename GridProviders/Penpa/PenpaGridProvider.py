import base64
import re
import zlib
from abc import abstractmethod
from html.parser import HTMLParser
from urllib.parse import unquote, urljoin, urlsplit

from rebrowser_playwright.async_api import BrowserContext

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


class PenpaGridProvider(PlaywrightGridProvider):
    @staticmethod
    @abstractmethod
    def get_grid_from_url(url: str):
        raise NotImplementedError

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
            lines = PenpaGridProvider.get_data_from_url(url).splitlines()
        except ValueError:
            return False
        if not lines:
            return False

        title_match = re.search(r"(?:^|,)Title:\s*(.*?)(?:,Author:|,,)", lines[0])
        return title_match is not None and title_match.group(1).casefold().startswith(expected_title.casefold())

    @staticmethod
    def get_layer_entries(state_line: str, layer_name: str) -> list[tuple[str, str]]:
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

            value_separator = state_line.find(":", key_end + 1, layer_end)
            if value_separator < 0:
                break

            value_start = value_separator + 1
            while value_start < layer_end and state_line[value_start].isspace():
                value_start += 1
            if value_start >= layer_end:
                break

            if state_line[value_start] == "[":
                value_end = state_line.find("]", value_start + 1, layer_end)
                if value_end < 0:
                    break
                value_end += 1
            else:
                value_end = state_line.find(",", value_start, layer_end)
                if value_end < 0:
                    value_end = layer_end

            entries.append((state_line[key_start + 1:key_end], state_line[value_start:value_end].strip()))
            cursor = value_end + (state_line[value_end:value_end + 1] == ",")

        return entries
