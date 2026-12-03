from unittest import IsolatedAsyncioTestCase
from unittest.mock import AsyncMock, Mock, patch

from Solvers.Board.Grid import Grid
from GridPlayers.Base.PlayStatus import PlayStatus
from GridPlayers.Base.PlaywrightPlayer import PlaywrightPlayer
from GridPlayers.Penpa.PenpaBricksPlayer import PenpaBricksPlayer


class PenpaBricksPlayerTests(IsolatedAsyncioTestCase):
    async def test_enters_only_empty_cells_in_the_penpa_answer_layer(self):
        solution = Grid([
            [1, 2],
            [2, 1],
        ])
        puzzle_grid = Grid([
            [1, None],
            [None, 1],
        ])
        page = Mock()
        page.url = "https://swaroopg92.github.io/penpa-edit/#m=solve&p=test"
        page.video = None
        page.wait_for_selector = AsyncMock()
        page.evaluate = AsyncMock(return_value=True)
        browser = Mock()
        browser.pages = [page]
        player = PenpaBricksPlayer(browser)

        with (
            patch.object(PlaywrightPlayer, "close", new_callable=AsyncMock),
            patch(
                "GridPlayers.Penpa.PenpaBricksPlayer.PenpaBricksGridProvider.get_grid_from_url",
                return_value=(puzzle_grid, Grid([[0, 0], [1, 1]])),
            ),
        ):
            status = await player.play(solution)

        self.assertIs(status, PlayStatus.SUCCESS)
        self.assertEqual([(15, 2), (20, 2)], page.evaluate.await_args.args[1])
        self.assertIn("pu.pu_a.number", page.evaluate.await_args.args[0])

    def test_rejects_solution_that_conflicts_with_a_clue(self):
        solution = Grid([[2]])
        puzzle_grid = Grid([[1]])

        with self.assertRaisesRegex(ValueError, "Bricks clue"):
            PenpaBricksPlayer._get_answer_entries(solution, puzzle_grid)

    def test_rejects_mismatched_grid_dimensions(self):
        solution = Grid([[1]])
        puzzle_grid = Grid([[None, None]])

        with self.assertRaisesRegex(ValueError, "matching dimensions"):
            PenpaBricksPlayer._get_answer_entries(solution, puzzle_grid)


if __name__ == "__main__":
    import unittest

    unittest.main()