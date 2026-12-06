from unittest import IsolatedAsyncioTestCase
from unittest.mock import AsyncMock, Mock, patch

from Solvers.Board.Grid import Grid
from GridPlayers.Base.PlayStatus import PlayStatus
from GridPlayers.Base.PlaywrightPlayer import PlaywrightPlayer
from GridPlayers.Penpa.PenpaSuguruPlayer import PenpaSuguruPlayer


class PenpaSuguruPlayerTests(IsolatedAsyncioTestCase):
    async def test_enters_only_empty_cells_in_the_penpa_answer_layer(self):
        solution = Grid([
            [1, 2],
            [2, 1],
        ])
        clues_grid = Grid([
            [1, None],
            [None, 1],
        ])
        regions_grid = Grid([
            [0, 0],
            [1, 1],
        ])
        page = Mock()
        page.url = "https://swaroopg92.github.io/penpa-edit/#m=solve&p=test"
        page.video = None
        page.wait_for_selector = AsyncMock()
        page.evaluate = AsyncMock(return_value=True)
        browser = Mock()
        browser.pages = [page]
        player = PenpaSuguruPlayer(browser)

        with (
            patch.object(PlaywrightPlayer, "close", new_callable=AsyncMock),
            patch(
                "GridPlayers.Penpa.PenpaSuguruPlayer.PenpaSuguruGridProvider.get_grid_from_url",
                return_value=(clues_grid, regions_grid),
            ),
        ):
            status = await player.play(solution)

        self.assertIs(status, PlayStatus.SUCCESS)
        self.assertEqual([(15, 2), (20, 2)], page.evaluate.await_args.args[1])
        self.assertIn("pu.pu_a.number", page.evaluate.await_args.args[0])

    def test_rejects_solution_that_conflicts_with_a_clue(self):
        with self.assertRaisesRegex(ValueError, "Suguru clue"):
            PenpaSuguruPlayer._get_answer_entries(Grid([[2]]), Grid([[1]]))

    def test_rejects_mismatched_grid_dimensions(self):
        with self.assertRaisesRegex(ValueError, "matching dimensions"):
            PenpaSuguruPlayer._get_answer_entries(Grid([[1]]), Grid([[None, None]]))


if __name__ == "__main__":
    import unittest

    unittest.main()