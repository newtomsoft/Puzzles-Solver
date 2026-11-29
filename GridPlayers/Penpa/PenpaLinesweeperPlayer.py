from Solvers.Board.IslandsGrid import IslandGrid
from Solvers.Board.Position import Position
from GridPlayers.Base.PlayStatus import PlayStatus
from GridPlayers.Base.PlaywrightPlayer import PlaywrightPlayer
from GridProviders.Penpa.PenpaLinesweeperGridProvider import PenpaLinesweeperGridProvider


class PenpaLinesweeperPlayer(PlaywrightPlayer):
    game_name = "linesweeper"

    async def play(self, solution: IslandGrid) -> PlayStatus:
        page = self.browser.pages[0]
        video, rectangle = await self._get_data_video_viewport(page)
        await page.wait_for_selector("#canvas")

        puzzle_grid = PenpaLinesweeperGridProvider.get_grid_from_url(page.url)
        path = self._get_loop_path(solution, puzzle_grid)

        await page.evaluate("() => pu.mode_set('line')")
        canvas_box = await page.locator("#canvas").bounding_box()
        if canvas_box is None:
            raise ValueError("Could not locate the Penpa+ puzzle canvas")

        cell_width = canvas_box["width"] / (solution.columns_number + 1)
        cell_height = canvas_box["height"] / (solution.rows_number + 1)

        for position, next_position in zip(path, path[1:]):
            x1 = canvas_box["x"] + (position.c + 1) * cell_width
            y1 = canvas_box["y"] + (position.r + 1) * cell_height
            x2 = canvas_box["x"] + (next_position.c + 1) * cell_width
            y2 = canvas_box["y"] + (next_position.r + 1) * cell_height
            await self._drag(page, x1, y1, x2, y2)

        await self.close()
        await self._process_video(video, rectangle)
        return PlayStatus.SUCCESS

    @staticmethod
    def _get_loop_path(solution: IslandGrid, puzzle_grid) -> list[Position]:
        if (solution.rows_number, solution.columns_number) != (puzzle_grid.rows_number, puzzle_grid.columns_number):
            raise ValueError("The solution and puzzle grids must have matching dimensions")

        path = solution.follow_path()
        if not path:
            raise ValueError("The Linesweeper solution does not contain a loop")
        if path[0] != path[-1]:
            path.append(path[0])
        if any(puzzle_grid[position] >= 0 for position in path[:-1]):
            raise ValueError("The Linesweeper loop cannot pass through numbered cells")
        return path

    @staticmethod
    async def _drag(page, x1: float, y1: float, x2: float, y2: float):
        await page.mouse.move(x1, y1)
        await page.mouse.down()
        await page.mouse.move(x2, y2, steps=3)
        await page.mouse.up()