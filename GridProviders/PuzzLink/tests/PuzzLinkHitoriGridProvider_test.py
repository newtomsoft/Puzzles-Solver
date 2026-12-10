import unittest

from Solvers.Board.Grid import Grid
from GridProviders.PuzzLink.PuzzLinkHitoriGridProvider import PuzzLinkHitoriGridProvider


class PuzzLinkHitoriGridProviderTests(unittest.TestCase):
    def test_decode_sample_url(self):
        url = 'https://puzz.link/p?hitori/10/10/37a76743717324513586a243a6417529397116a193916865773919275a4a9265488782a698a24a94658494a61a987a172469'

        expected = Grid([
            [3, 7, 10, 7, 6, 7, 4, 3, 7, 1],
            [7, 3, 2, 4, 5, 1, 3, 5, 8, 6],
            [10, 2, 4, 3, 10, 6, 4, 1, 7, 5],
            [2, 9, 3, 9, 7, 1, 1, 6, 10, 1],
            [9, 3, 9, 1, 6, 8, 6, 5, 7, 7],
            [3, 9, 1, 9, 2, 7, 5, 10, 4, 10],
            [9, 2, 6, 5, 4, 8, 8, 7, 8, 2],
            [10, 6, 9, 8, 10, 2, 4, 10, 9, 4],
            [6, 5, 8, 4, 9, 4, 10, 6, 1, 10],
            [9, 8, 7, 10, 1, 7, 2, 4, 6, 9],
        ])

        self.assertEqual(expected, PuzzLinkHitoriGridProvider._parse_url(url))

    def test_decode_extended_numbers_and_empty_cells(self):
        grid = PuzzLinkHitoriGridProvider._parse_url('https://puzz.link/p?hitori/2/2/1-10a@')

        self.assertEqual(Grid([[1, 36], [10, None]]), grid)

    def test_reject_incomplete_grid(self):
        with self.assertRaises(ValueError):
            PuzzLinkHitoriGridProvider._parse_url('https://puzz.link/p?hitori/2/2/123')


if __name__ == '__main__':
    unittest.main()