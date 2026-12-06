import unittest

from Solvers.Board.Grid import Grid
from GridProviders.PuzzLink.PuzzLinkSashikazuneGridProvider import PuzzLinkSashikazuneGridProvider


class PuzzLinkSashikazuneGridProviderTests(unittest.TestCase):
    def test_decode_official_fixture(self):
        url = "https://puzz.link/p?sashikazune/11/11/m1j3j3h36x321g1m2j5g35g2i2g2g3m2m2g3o3h1t72i"
        grid = PuzzLinkSashikazuneGridProvider._parse_url(url)

        self.assertEqual(11, grid.rows_number)
        self.assertEqual(11, grid.columns_number)
        self.assertEqual(24, sum(value is not None for _, value in grid))
        self.assertEqual(Grid([
            [None, None, None, None, None, None, None, 1, None, None, None],
            [None, 3, None, None, None, None, 3, None, None, 3, 6],
            [None, None, None, None, None, None, None, None, None, None, None],
            [None, None, None, None, None, None, None, 3, 2, 1, None],
            [1, None, None, None, None, None, None, None, 2, None, None],
            [None, None, 5, None, 3, 5, None, 2, None, None, None],
            [2, None, 2, None, 3, None, None, None, None, None, None],
            [None, 2, None, None, None, None, None, None, None, 2, None],
            [3, None, None, None, None, None, None, None, None, None, 3],
            [None, None, 1, None, None, None, None, None, None, None, None],
            [None, None, None, None, None, None, 7, 2, None, None, None],
        ]), grid)

    def test_reject_invalid_url(self):
        with self.assertRaises(ValueError):
            PuzzLinkSashikazuneGridProvider._parse_url("https://puzz.link/p?sashikazune/11")


if __name__ == "__main__":
    unittest.main()
