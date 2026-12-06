from rebrowser_playwright.async_api import BrowserContext

from Solvers.Board.Grid import Grid
from GridProviders.PlaywrightGridProvider import PlaywrightGridProvider


class PuzzLinkSashikazuneGridProvider(PlaywrightGridProvider):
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
        if len(parts) < 4 or parts[0] != "sashikazune":
            raise ValueError(f"Invalid puzz.link sashikazune URL: {url}")

        try:
            cols = int(parts[1])
            rows = int(parts[2])
        except ValueError as error:
            raise ValueError(f"Invalid puzz.link sashikazune URL: {url}") from error
        if rows <= 0 or cols <= 0:
            raise ValueError(f"Invalid puzz.link sashikazune URL: {url}")

        numbers = PuzzLinkSashikazuneGridProvider._decode_number16(parts[3], rows * cols)
        return Grid([numbers[r * cols:(r + 1) * cols] for r in range(rows)])

    @staticmethod
    def _decode_number16(body: str, max_cells: int) -> list[int | None]:
        numbers: list[int | None] = [None] * max_cells
        i = 0
        cell = 0

        while i < len(body) and cell < max_cells:
            char = body[i]

            if "0" <= char <= "9" or "a" <= char <= "f":
                numbers[cell] = int(char, 16)
                i += 1
                cell += 1
            elif char in "-+=" or char == "%" or char in "*$":
                lengths = {"-": 2, "+": 3, "=": 3, "%": 3, "*": 4, "$": 5}
                length = lengths[char]
                value = int(body[i + 1:i + length + 1], 16)
                offsets = {"=": 4096, "%": 8192, "*": 12240, "$": 77776}
                numbers[cell] = value + offsets.get(char, 0)
                i += length + 1
                cell += 1
            elif char == ".":
                i += 1
                cell += 1
            elif "g" <= char <= "z":
                cell += int(char, 36) - 15
                i += 1
            else:
                raise ValueError(f"Invalid character in puzz.link sashikazune data: {char}")

        return numbers
