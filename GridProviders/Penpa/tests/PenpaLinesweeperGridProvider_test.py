import base64
import zlib
from unittest import TestCase

from Solvers.Board.Grid import Grid
from GridProviders.Penpa.PenpaLinesweeperGridProvider import PenpaLinesweeperGridProvider


def _build_url(title="Linesweeper [LINE-5-010P]"):
    state = (
        '{zR:{z_:[]},zU:{z_:[]},z8:{z_:[]},zS:{},'
        'zN:{"30":["3",1,"10"],"37":["5",1,"10"],"49":["8",1,"10"],'
        '"59":["6",1,"10"],"66":["8",1,"10"],"78":["6",1,"10"],'
        '"90":["7",1,"10"],"102":["4",1,"10"],"109":["5",1,"10"],'
        '"129":["7",1,"10"],"133":["6",1,"10"],"136":["6",1,"10"],'
        '"145":["7",1,"10"],"161":["5",1,"10"]},'
        'z1:{},zY:{},zF:{},z2:{}}'
    )
    data = "\n".join((
        f"square,10,10,38,0,1,1,418,418,286,286,0,0,0,0,Title: {title},Author: Test,,Rules",
        "[0,0,0,0]",
        "[]",
        state,
    ))
    compressor = zlib.compressobj(wbits=-15)
    compressed_data = compressor.compress(data.encode("utf-8")) + compressor.flush()
    puzzle_data = base64.b64encode(compressed_data).decode("ascii")
    return f"https://swaroopg92.github.io/penpa-edit/#m=solve&p={puzzle_data}"


class PenpaLinesweeperGridProviderTests(TestCase):
    def test_decodes_ten_by_ten_grid_clues(self):
        grid = PenpaLinesweeperGridProvider.get_grid_from_url(_build_url())
        expected = [[-1 for _ in range(10)] for _ in range(10)]
        for row, column, value in (
            (0, 0, 3), (0, 7, 5), (1, 5, 8), (2, 1, 6), (2, 8, 8), (3, 6, 6),
            (4, 4, 7), (5, 2, 4), (5, 9, 5), (7, 1, 7), (7, 5, 6), (7, 8, 6),
            (8, 3, 7), (9, 5, 5),
        ):
            expected[row][column] = value

        self.assertEqual(Grid(expected), grid)

    def test_matches_linesweeper_penpa_title_only(self):
        self.assertTrue(PenpaLinesweeperGridProvider.is_linesweeper_url(_build_url()))
        self.assertFalse(PenpaLinesweeperGridProvider.is_linesweeper_url(_build_url("Multiple Snakes")))

    def test_rejects_urls_without_penpa_data(self):
        with self.assertRaises(ValueError):
            PenpaLinesweeperGridProvider.get_grid_from_url("https://swaroopg92.github.io/penpa-edit/")