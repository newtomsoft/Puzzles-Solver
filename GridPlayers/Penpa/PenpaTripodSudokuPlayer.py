from Solvers.Board.Grid import Grid
from Solvers.Board.Position import Position
from GridPlayers.Base.PlaywrightPlayer import PlaywrightPlayer
from GridProviders.Penpa.PenpaTripodSudokuGridProvider import PenpaTripodSudokuGridProvider


class PenpaTripodSudokuPlayer(PlaywrightPlayer):
    game_name = "tripodsudoku"

    async def play(self, solution: tuple[Grid, set[frozenset[Position]]]):
        numbers, walls = solution
        page = self.browser.pages[0]
        video, rectangle = await self._get_data_video_viewport(page)
        await page.wait_for_selector("#canvas")

        puzzle_grid, _ = PenpaTripodSudokuGridProvider.get_grid_from_url(page.url)

        await page.evaluate("() => pu.mode_set('lineE')")
        canvas_box = await self._get_canvas_box(page)
        cell_width = canvas_box["width"] / (numbers.columns_number + 1)
        cell_height = canvas_box["height"] / (numbers.rows_number + 1)

        for wall in walls:
            first, second = sorted(wall, key=lambda position: (position.r, position.c))
            if first.r == second.r:
                x = canvas_box["x"] + (first.c + 1.5) * cell_width
                await self._drag(
                    page,
                    x,
                    canvas_box["y"] + (first.r + 0.5) * cell_height,
                    x,
                    canvas_box["y"] + (first.r + 1.5) * cell_height,
                )
            else:
                y = canvas_box["y"] + (first.r + 1.5) * cell_height
                await self._drag(
                    page,
                    canvas_box["x"] + (first.c + 0.5) * cell_width,
                    y,
                    canvas_box["x"] + (first.c + 1.5) * cell_width,
                    y,
                )

        await page.evaluate("() => pu.mode_set('number')")
        canvas_box = await self._get_canvas_box(page)
        cell_width = canvas_box["width"] / (numbers.columns_number + 1)
        cell_height = canvas_box["height"] / (numbers.rows_number + 1)
        for position, value in numbers:
            if value and puzzle_grid[position] == -1:
                x = canvas_box["x"] + (position.c + 1) * cell_width
                y = canvas_box["y"] + (position.r + 1) * cell_height
                await page.mouse.click(x, y)
                await page.keyboard.press(str(value))

        await self.close()
        await self._process_video(video, rectangle)

    @staticmethod
    async def _get_canvas_box(page):
        canvas_box = await page.locator("#canvas").bounding_box()
        if canvas_box is None:
            raise ValueError("Could not locate the Penpa+ puzzle canvas")
        return canvas_box

    @staticmethod
    async def _drag(page, x1: float, y1: float, x2: float, y2: float):
        await page.mouse.move(x1, y1)
        await page.mouse.down()
        await page.mouse.move(x2, y2, steps=3)
        await page.mouse.up()
