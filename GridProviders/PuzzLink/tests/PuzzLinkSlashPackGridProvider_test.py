import unittest

from Solvers.Board.Grid import Grid
from GridProviders.PuzzLink.PuzzLinkSlashPackGridProvider import PuzzLinkSlashPackGridProvider

_ = None


class PuzzLinkSlashPackGridProviderTests(unittest.TestCase):
    def test_parse_url(self):
        url = 'https://puzz.link/p?slashpack/10/10/h41g1h4h26g7g2g5k6j1h3h4g3k5g5g5i3i2g2g7i4i4i7g1h7k32h1g3g7g6g5h6g6'
        grid = PuzzLinkSlashPackGridProvider._parse_url(url)

        self.assertEqual(10, grid.rows_number)
        self.assertEqual(10, grid.columns_number)

        expected = Grid([
            [_, _, 4, 1, _, 1, _, _, 4, _],
            [_, 2, 6, _, 7, _, 2, _, 5, _],
            [_, _, _, _, 6, _, _, _, _, 1],
            [_, _, 3, _, _, 4, _, 3, _, _],
            [_, _, _, 5, _, 5, _, 5, _, _],
            [_, 3, _, _, _, 2, _, 2, _, 7],
            [_, _, _, 4, _, _, _, 4, _, _],
            [_, 7, _, 1, _, _, 7, _, _, _],
            [_, _, 3, 2, _, _, 1, _, 3, _],
            [7, _, 6, _, 5, _, _, 6, _, 6],
        ])

        self.assertEqual(expected, grid)

    def test_parse_question_mark(self):
        grid = PuzzLinkSlashPackGridProvider._parse_url('https://puzz.link/p?slashpack/2/2/.h1')

        self.assertEqual(Grid([['?', None], [None, 1]]), grid)

    def test_invalid_puzzle_type(self):
        with self.assertRaises(ValueError) as context:
            PuzzLinkSlashPackGridProvider._parse_url('https://puzz.link/p?akari/2/2/12')

        self.assertIn('Invalid puzz.link slashpack URL', str(context.exception))


if __name__ == '__main__':
    unittest.main()
