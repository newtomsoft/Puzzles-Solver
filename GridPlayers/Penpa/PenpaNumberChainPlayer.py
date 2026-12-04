from Solvers.Board.Grid import Grid
from Solvers.Board.LinearPathGrid import LinearPathGrid
from Solvers.Board.Position import Position
from GridPlayers.Base.PlayStatus import PlayStatus
from GridPlayers.Base.PlaywrightPlayer import PlaywrightPlayer
from GridProviders.Penpa.PenpaNumberChainGridProvider import PenpaNumberChainGridProvider


class PenpaNumberChainPlayer(PlaywrightPlayer):
    game_name = "number_chain"

    async def play(self, solution: LinearPathGrid) -> PlayStatus:
        page = self.browser.pages[0]
        video, rectangle = await self._get_data_video_viewport(page)
        await page.wait_for_selector("#canvas")

        puzzle_grid = PenpaNumberChainGridProvider.get_grid_from_url(page.url)
        answer_entries = self._get_answer_entries(solution, puzzle_grid)
        result = await page.evaluate(
            """entries => {
              if (pu.mode.qa !== 'pu_a') pu.mode_qa('pu_a');
              pu.pu_a.line = {};
              for (const [first, second] of entries) {
                pu.pu_a.line[`${first},${second}`] = 3;
              }
              pu.redraw();
              return Object.keys(pu.pu_a.line).length === entries.length
                && entries.every(([first, second]) => pu.pu_a.line[`${first},${second}`] === 3);
            }""",
            answer_entries,
        )
        if not result:
            raise ValueError("Penpa+ did not register every Number Chain answer segment")

        await self.close()
        await self._process_video(video, rectangle)
        return PlayStatus.SUCCESS

    @staticmethod
    def _get_answer_entries(solution: LinearPathGrid, puzzle_grid: Grid[int]) -> list[tuple[int, int]]:
        if (solution.rows_number, solution.columns_number) != (
            puzzle_grid.rows_number,
            puzzle_grid.columns_number,
        ):
            raise ValueError("The solution and puzzle grids must have matching dimensions")

        path = solution.path
        if not path:
            raise ValueError("The Number Chain solution does not contain a path")
        expected_start = Position(0, 0)
        expected_end = Position(puzzle_grid.rows_number - 1, puzzle_grid.columns_number - 1)
        if path[0] != expected_start or path[-1] != expected_end:
            raise ValueError("The Number Chain path must go from the top-left to the bottom-right cell")

        index_width = puzzle_grid.columns_number + 4
        segments = set()
        for position, next_position in zip(path, path[1:]):
            if not (0 <= position.r < puzzle_grid.rows_number and 0 <= position.c < puzzle_grid.columns_number):
                raise ValueError("A Number Chain path cell is outside the puzzle grid")
            if position.distance_to(next_position) != 1:
                raise ValueError("A Number Chain path must connect orthogonally adjacent cells")

            first_index = (position.r + 2) * index_width + position.c + 2
            second_index = (next_position.r + 2) * index_width + next_position.c + 2
            segments.add(tuple(sorted((first_index, second_index))))

        return sorted(segments)
