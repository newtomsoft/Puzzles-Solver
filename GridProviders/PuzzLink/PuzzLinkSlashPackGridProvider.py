from playwright.async_api import BrowserContext

from GridProviders.PlaywrightGridProvider import PlaywrightGridProvider
from Solvers.Board.Grid import Grid


class PuzzLinkSlashPackGridProvider(PlaywrightGridProvider):
    async def scrap_grid(self, browser: BrowserContext, url):
        if len(browser.pages) == 0:
            page = await browser.new_page()
        else:
            page = browser.pages[0]

        await page.goto(url)
        await page.wait_for_selector('#divques svg', state='visible')
        await page.wait_for_function("typeof ui !== 'undefined' && ui.puzzle && ui.puzzle.board")

        return self._parse_url(url)

    @staticmethod
    def _parse_url(url: str) -> Grid:
        if '?' in url:
            path = url.split('?', 1)[1]
        else:
            path = url

        path = path.split('&', 1)[0].split('#', 1)[0]
        parts = [part for part in path.split('/') if part]
        if len(parts) < 4 or parts[0] != 'slashpack':
            raise ValueError(f'Invalid puzz.link slashpack URL: {url}')

        columns = int(parts[1])
        rows = int(parts[2])
        body = parts[3]

        values = PuzzLinkSlashPackGridProvider._decode_number16(body, rows * columns)
        matrix = [[values[r * columns + c] for c in range(columns)] for r in range(rows)]
        return Grid(matrix)

    @staticmethod
    def _decode_number16(body: str, max_cells: int) -> list:
        values = [None] * max_cells
        index = 0
        cell = 0

        while index < len(body) and cell < max_cells:
            char = body[index]

            if '0' <= char <= '9' or 'a' <= char <= 'f':
                values[cell] = int(char, 16)
                index += 1
                cell += 1
            elif char == '.':
                values[cell] = '?'
                index += 1
                cell += 1
            elif char == '-':
                values[cell] = int(body[index + 1:index + 3], 16)
                index += 3
                cell += 1
            elif char == '+':
                values[cell] = int(body[index + 1:index + 4], 16)
                index += 4
                cell += 1
            elif char == '=':
                values[cell] = int(body[index + 1:index + 4], 16) + 4096
                index += 4
                cell += 1
            elif char == '%' or char == '@':
                values[cell] = int(body[index + 1:index + 4], 16) + 8192
                index += 4
                cell += 1
            elif char == '*':
                values[cell] = int(body[index + 1:index + 5], 16) + 12240
                index += 5
                cell += 1
            elif char == '$':
                values[cell] = int(body[index + 1:index + 6], 16) + 77776
                index += 6
                cell += 1
            elif 'g' <= char <= 'z':
                cell += int(char, 36) - 15
                index += 1
            else:
                index += 1

        return values
