import unittest
from unittest.mock import AsyncMock

from Solvers.Board.Grid import Grid
from GridPlayers.Base.PlayStatus import PlayStatus
from GridPlayers.PuzzLink.PuzzLinkHitoriPlayer import PuzzLinkHitoriPlayer


class _FakeMouse:
    def __init__(self):
        self.clicks = []

    async def click(self, x, y):
        self.clicks.append((x, y))


class _FakePage:
    def __init__(self):
        self.mouse = _FakeMouse()
        self.wait_for_selector = AsyncMock()
        self.wait_for_function = AsyncMock()
        self.evaluate = AsyncMock(return_value={
            'x0': 10,
            'y0': 20,
            'bw': 5,
            'bh': 5,
            'canvasX': 100,
            'canvasY': 50,
            'cols': 2,
            'rows': 2,
        })


class _TestHitoriPlayer(PuzzLinkHitoriPlayer):
    @classmethod
    async def _get_data_video_viewport(cls, page):
        return None, None

    @classmethod
    async def _process_video(cls, video_file, rect, start_time=0):
        return None


class PuzzLinkHitoriPlayerTests(unittest.IsolatedAsyncioTestCase):
    async def test_clicks_only_black_cells(self):
        page = _FakePage()
        browser = type('FakeBrowser', (), {'pages': [page]})()
        player = _TestHitoriPlayer(browser)
        player.close = AsyncMock()

        result = await player.play(Grid([[False, 1], [2, False]]))

        self.assertEqual(PlayStatus.SUCCESS, result)
        self.assertEqual([(115, 75), (125, 85)], page.mouse.clicks)
        player.close.assert_awaited_once()


if __name__ == '__main__':
    unittest.main()