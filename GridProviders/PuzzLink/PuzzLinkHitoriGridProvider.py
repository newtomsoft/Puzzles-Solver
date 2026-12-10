from rebrowser_playwright.async_api import BrowserContext

from Solvers.Board.Grid import Grid
from GridProviders.PlaywrightGridProvider import PlaywrightGridProvider


class PuzzLinkHitoriGridProvider(PlaywrightGridProvider):
    async def scrap_grid(self, browser: BrowserContext, url):
        if len(browser.pages) == 0:
            page = await browser.new_page()
        else:
            page = browser.pages[0]

        await page.goto(url)
        await page.wait_for_selector("#divques svg", state="visible")
        await page.wait_for_function("typeof ui !== 'undefined' && ui.puzzle && ui.puzzle.board")

        return self._parse_url(url)

    @staticmethod
    def _parse_url(url: str) -> Grid:
        if "?" in url:
            path = url.split("?", 1)[1]
        else:
            path = url

        path = path.split("&", 1)[0].split("#", 1)[0]
        parts = [part for part in path.split("/") if part]
        if len(parts) < 4 or parts[0] != "hitori":
            raise ValueError(f"Invalid puzz.link hitori URL: {url}")

        try:
            cols = int(parts[1])
            rows = int(parts[2])
        except ValueError as error:
            raise ValueError(f"Invalid puzz.link hitori URL: {url}") from error

        if rows <= 0 or cols <= 0:
            raise ValueError(f"Invalid puzz.link hitori dimensions: {rows}x{cols}")

        values = PuzzLinkHitoriGridProvider._decode_body(parts[3], rows * cols)
        return Grid([values[row * cols:(row + 1) * cols] for row in range(rows)])

    @staticmethod
    def _decode_body(body: str, cell_count: int) -> list[int | None]:
        values = []
        index = 0
        while index < len(body) and len(values) < cell_count:
            char = body[index]
            if char == "-":
                encoded_number = body[index + 1:index + 3]
                if len(encoded_number) != 2:
                    raise ValueError("Invalid multi-character number in puzz.link hitori URL")
                try:
                    value = int(encoded_number, 36)
                except ValueError as error:
                    raise ValueError("Invalid number in puzz.link hitori URL") from error
                index += 3
            elif char in "@%.":
                value = None
                index += 1
            else:
                try:
                    value = int(char, 36)
                except ValueError as error:
                    raise ValueError(f"Invalid character in puzz.link hitori URL: {char}") from error
                index += 1

            values.append(value)

        if len(values) != cell_count:
            raise ValueError(f"Expected {cell_count} cells in puzz.link hitori URL, found {len(values)}")

        return values