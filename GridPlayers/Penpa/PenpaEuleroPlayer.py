from Solvers.Board.Grid import Grid
from GridPlayers.Base.PlayStatus import PlayStatus
from GridPlayers.Base.PlaywrightPlayer import PlaywrightPlayer
from GridProviders.Penpa.PenpaEuleroGridProvider import PenpaEuleroGridProvider


class PenpaEuleroPlayer(PlaywrightPlayer):
    game_name = "eulero"

    async def play(self, solution: Grid[tuple[str, int]]) -> PlayStatus:
        page = self.browser.pages[0]
        video, rectangle = await self._get_data_video_viewport(page)
        await page.wait_for_selector("#canvas")

        puzzle_grid = PenpaEuleroGridProvider.get_grid_from_url(page.url)
        answer_entries = self._get_answer_entries(solution, puzzle_grid)

        await page.evaluate("() => pu.mode_set('number')")
        canvas_box = await page.locator("#canvas").bounding_box()
        if canvas_box is None:
            raise ValueError("Could not locate the Penpa+ puzzle canvas")

        cell_width = canvas_box["width"] / (solution.columns_number * 2 + 1)
        cell_height = canvas_box["height"] / (solution.rows_number + 1)
        for row, column, value in answer_entries:
            x = canvas_box["x"] + (column + 1) * cell_width
            y = canvas_box["y"] + (row + 1) * cell_height
            await page.mouse.click(x, y)
            await page.keyboard.press(value)

        await self.close()
        await self._process_video(video, rectangle)
        return PlayStatus.SUCCESS

    @staticmethod
    def _get_answer_entries(
        solution: Grid[tuple[str, int]],
        puzzle_grid: Grid[tuple[str | None, int | None]],
    ) -> list[tuple[int, int, str]]:
        if (solution.rows_number, solution.columns_number) != (
            puzzle_grid.rows_number,
            puzzle_grid.columns_number,
        ):
            raise ValueError("The solution and puzzle grids must have matching dimensions")

        entries = []
        for position, (letter, digit) in solution:
            clue_letter, clue_digit = puzzle_grid[position]
            if clue_letter is not None and clue_letter != letter:
                raise ValueError("The solution does not match an Eulero letter clue")
            if clue_digit is not None and clue_digit != digit:
                raise ValueError("The solution does not match an Eulero digit clue")

            if clue_letter is None:
                entries.append((position.r, position.c * 2, letter))
            if clue_digit is None:
                entries.append((position.r, position.c * 2 + 1, str(digit)))
        return entries