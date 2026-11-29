from Solvers.Board.Grid import Grid
from GridPlayers.Base.PlayStatus import PlayStatus
from GridPlayers.Base.PlaywrightPlayer import PlaywrightPlayer
from GridProviders.Penpa.PenpaMultipleSnakesGridProvider import PenpaMultipleSnakesGridProvider


class PenpaMultipleSnakesPlayer(PlaywrightPlayer):
    game_name = "multiple-snakes"

    async def play(self, solution: Grid) -> PlayStatus:
        page = self.browser.pages[0]
        video, rectangle = await self._get_data_video_viewport(page)
        await page.wait_for_selector("#canvas")

        endpoint_grid, _, _ = PenpaMultipleSnakesGridProvider.get_grid_from_url(page.url)
        canvas_box = await page.locator("#canvas").bounding_box()
        if canvas_box is None:
            raise ValueError("Could not locate the Penpa+ puzzle canvas")

        cell_width = canvas_box["width"] / (solution.columns_number + 2)
        cell_height = canvas_box["height"] / (solution.rows_number + 2)

        for position, value in solution:
            if value and not endpoint_grid[position]:
                x = canvas_box["x"] + (position.c + 1.5) * cell_width
                y = canvas_box["y"] + (position.r + 1.5) * cell_height
                await page.mouse.click(x, y)

        await self.close()
        await self._process_video(video, rectangle)
        return PlayStatus.SUCCESS