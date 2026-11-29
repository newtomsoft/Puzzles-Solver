from unittest import IsolatedAsyncioTestCase
from unittest.mock import AsyncMock, Mock, patch

from Solvers.Board.Grid import Grid
from Solvers.Puzzles.Linesweeper.LinesweeperSolver import LinesweeperSolver
from GridPlayers.Base.PlayStatus import PlayStatus
from GridPlayers.Base.PlaywrightPlayer import PlaywrightPlayer
from GridPlayers.Penpa.PenpaLinesweeperPlayer import PenpaLinesweeperPlayer


class PenpaLinesweeperPlayerTests(IsolatedAsyncioTestCase):
    async def test_draws_the_solution_in_penpa_line_mode(self):
        puzzle_grid = Grid([
            [-1, 3, -1, -1],
            [-1, -1, -1, -1],
            [-1, -1, -1, -1],
            [3, -1, -1, 2],
        ])
        solution = LinesweeperSolver(puzzle_grid).get_solution()
        page = Mock()
        page.url = "https://swaroopg92.github.io/penpa-edit/#m=solve&p=test"
        page.video = None
        page.wait_for_selector = AsyncMock()
        page.evaluate = AsyncMock()
        page.mouse.move = AsyncMock()
        page.mouse.down = AsyncMock()
        page.mouse.up = AsyncMock()
        page.locator.return_value.bounding_box = AsyncMock(
            return_value={"x": 0, "y": 0, "width": 190, "height": 190}
        )
        browser = Mock()
        browser.pages = [page]
        player = PenpaLinesweeperPlayer(browser)

        with (
            patch.object(PlaywrightPlayer, "close", new_callable=AsyncMock),
            patch(
                "GridPlayers.Penpa.PenpaLinesweeperPlayer.PenpaLinesweeperGridProvider.get_grid_from_url",
                return_value=puzzle_grid,
            ),
        ):
            status = await player.play(solution)

        self.assertIs(status, PlayStatus.SUCCESS)
        page.evaluate.assert_awaited_once_with("() => pu.mode_set('line')")
        self.assertEqual(len(player._get_loop_path(solution, puzzle_grid)) - 1, page.mouse.down.await_count)