from unittest import IsolatedAsyncioTestCase
from unittest.mock import AsyncMock, Mock, patch

from Solvers.Board.Grid import Grid
from GridPlayers.Base.PlayStatus import PlayStatus
from GridPlayers.Base.PlaywrightPlayer import PlaywrightPlayer
from GridPlayers.Penpa.PenpaSashikazunePlayer import PenpaSashikazunePlayer


class PenpaSashikazunePlayerTests(IsolatedAsyncioTestCase):
    async def test_draws_region_boundaries_in_penpa_line_mode(self):
        solution = Grid([
            [1, 1],
            [2, 1],
        ])
        puzzle_grid = Grid([
            [None, None],
            [None, None],
        ])
        page = Mock()
        page.url = "https://swaroopg92.github.io/penpa-edit/#m=solve&p=test"
        page.video = None
        page.wait_for_selector = AsyncMock()
        page.evaluate = AsyncMock()
        page.mouse.move = AsyncMock()
        page.mouse.down = AsyncMock()
        page.mouse.up = AsyncMock()
        page.locator.return_value.bounding_box = AsyncMock(
            return_value={"x": 10, "y": 20, "width": 300, "height": 300}
        )
        browser = Mock()
        browser.pages = [page]
        player = PenpaSashikazunePlayer(browser)

        with (
            patch.object(PlaywrightPlayer, "close", new_callable=AsyncMock),
            patch(
                "GridPlayers.Penpa.PenpaSashikazunePlayer.PenpaSashikazuneGridProvider.get_grid_from_url",
                return_value=puzzle_grid,
            ),
        ):
            status = await player.play(solution)

        self.assertIs(status, PlayStatus.SUCCESS)
        page.evaluate.assert_awaited_once_with("() => pu.mode_set('lineE')")
        self.assertEqual(2, page.mouse.down.await_count)
        self.assertEqual((60, 170), page.mouse.move.await_args_list[0].args)
        self.assertEqual((160, 170), page.mouse.move.await_args_list[1].args)
        self.assertEqual((160, 170), page.mouse.move.await_args_list[2].args)
        self.assertEqual((160, 270), page.mouse.move.await_args_list[3].args)

    async def test_rejects_mismatched_grid_dimensions(self):
        page = Mock()
        page.url = "https://swaroopg92.github.io/penpa-edit/#m=solve&p=test"
        page.video = None
        page.wait_for_selector = AsyncMock()
        browser = Mock()
        browser.pages = [page]
        player = PenpaSashikazunePlayer(browser)

        with patch(
            "GridPlayers.Penpa.PenpaSashikazunePlayer.PenpaSashikazuneGridProvider.get_grid_from_url",
            return_value=Grid([[None, None]]),
        ), self.assertRaisesRegex(ValueError, "matching dimensions"):
            await player.play(Grid([[1]]))


if __name__ == "__main__":
    import unittest

    unittest.main()