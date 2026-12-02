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

        index_width = solution.columns_number + 5
        answer_data = [
            ((row + 2) * index_width + column + 2, value)
            for row, column, value in answer_entries
        ]
        result = await page.evaluate(
            """entries => {
              if (pu.pu_q) pu.pu_q.number = {};
              if (pu.mode.qa !== 'pu_a') pu.mode_qa('pu_a');
              pu.pu_a.number = {};
              for (const [index, value] of entries) {
                pu.pu_a.number[index] = [value, 1, '1'];
              }
              pu.redraw();
              return Object.keys(pu.pu_a.number).length === entries.length
                && entries.every(([index, value]) => pu.pu_a.number[index]?.[0] === value);
            }""",
            answer_data,
        )
        if not result:
            raise ValueError("Penpa+ did not register every Eulero answer pair")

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

            entries.append((position.r, position.c, f"{letter}{digit}"))
        return entries
