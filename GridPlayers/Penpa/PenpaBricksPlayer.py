from Solvers.Board.Grid import Grid
from GridPlayers.Base.PlayStatus import PlayStatus
from GridPlayers.Base.PlaywrightPlayer import PlaywrightPlayer
from GridProviders.Penpa.PenpaBricksGridProvider import PenpaBricksGridProvider


class PenpaBricksPlayer(PlaywrightPlayer):
    game_name = "bricks"

    async def play(self, solution: Grid[int]) -> PlayStatus:
        page = self.browser.pages[0]
        video, rectangle = await self._get_data_video_viewport(page)
        await page.wait_for_selector("#canvas")

        puzzle_grid, _ = PenpaBricksGridProvider.get_grid_from_url(page.url)
        answer_entries = self._get_answer_entries(solution, puzzle_grid)
        index_width = solution.columns_number + 4
        answer_data = [
            ((row + 2) * index_width + column + 2, value)
            for row, column, value in answer_entries
        ]
        result = await page.evaluate(
            """entries => {
              if (pu.mode.qa !== 'pu_a') pu.mode_qa('pu_a');
              pu.pu_a.number = {};
              for (const [index, value] of entries) {
                pu.pu_a.number[index] = [String(value), 1, '1'];
              }
              pu.redraw();
              return Object.keys(pu.pu_a.number).length === entries.length
                && entries.every(([index, value]) => pu.pu_a.number[index]?.[0] === String(value));
            }""",
            answer_data,
        )
        if not result:
            raise ValueError("Penpa+ did not register every Bricks answer")

        await self.close()
        await self._process_video(video, rectangle)
        return PlayStatus.SUCCESS

    @staticmethod
    def _get_answer_entries(solution: Grid[int], puzzle_grid: Grid[int | None]) -> list[tuple[int, int, int]]:
        if (solution.rows_number, solution.columns_number) != (
            puzzle_grid.rows_number,
            puzzle_grid.columns_number,
        ):
            raise ValueError("The solution and puzzle grids must have matching dimensions")

        entries = []
        for position, value in solution:
            clue = puzzle_grid[position]
            if clue is not None and clue != value:
                raise ValueError("The solution does not match a Bricks clue")
            if clue is None:
                entries.append((position.r, position.c, value))
        return entries