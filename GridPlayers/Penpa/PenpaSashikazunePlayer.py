from Solvers.Board.Grid import Grid
from GridPlayers.Base.PlayStatus import PlayStatus
from GridPlayers.Base.PlaywrightPlayer import PlaywrightPlayer
from GridProviders.Penpa.PenpaSashikazuneGridProvider import PenpaSashikazuneGridProvider


class PenpaSashikazunePlayer(PlaywrightPlayer):
    game_name = "sashikazune"

    async def play(self, solution: Grid) -> PlayStatus:
        page = self.browser.pages[0]
        video, rectangle = await self._get_data_video_viewport(page)
        await page.wait_for_selector("#canvas")

        puzzle_grid = PenpaSashikazuneGridProvider.get_grid_from_url(page.url)
        if (solution.rows_number, solution.columns_number) != (
            puzzle_grid.rows_number,
            puzzle_grid.columns_number,
        ):
            raise ValueError("The solution and puzzle grids must have matching dimensions")

        canvas_box = await page.locator("#canvas").bounding_box()
        if canvas_box is None:
            raise ValueError("Could not locate the Penpa+ puzzle canvas")

        await page.evaluate("() => pu.mode_set('lineE')")
        cell_width = canvas_box["width"] / (solution.columns_number + 1)
        cell_height = canvas_box["height"] / (solution.rows_number + 1)

        for first, second in solution.find_different_neighbors_positions():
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

        await self.close()
        await self._process_video(video, rectangle)
        return PlayStatus.SUCCESS

    @staticmethod
    async def _drag(page, x1: float, y1: float, x2: float, y2: float):
        await page.mouse.move(x1, y1)
        await page.mouse.down()
        await page.mouse.move(x2, y2, steps=3)
        await page.mouse.up()