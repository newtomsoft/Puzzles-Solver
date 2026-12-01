from unittest import TestCase

from Solvers.Board.Grid import Grid
from GridPlayers.Penpa.PenpaEuleroPlayer import PenpaEuleroPlayer


class PenpaEuleroPlayerTests(TestCase):
    def test_maps_pairs_to_adjacent_penpa_cells_and_skips_clues(self):
        solution: Grid[tuple[str, int]] = Grid([
            [("A", 1), ("B", 2)],
            [("B", 2), ("A", 1)],
        ])
        puzzle_grid: Grid[tuple[str | None, int | None]] = Grid([
            [("A", None), (None, 2)],
            [(None, None), (None, None)],
        ])

        self.assertEqual([
            (0, 1, "1"),
            (0, 2, "B"),
            (1, 0, "B"),
            (1, 1, "2"),
            (1, 2, "A"),
            (1, 3, "1"),
        ], PenpaEuleroPlayer._get_answer_entries(solution, puzzle_grid))

    def test_rejects_solution_that_conflicts_with_a_clue(self):
        solution: Grid[tuple[str, int]] = Grid([[('B', 1)]])
        puzzle_grid: Grid[tuple[str | None, int | None]] = Grid([[('A', None)]])

        with self.assertRaisesRegex(ValueError, "letter clue"):
            PenpaEuleroPlayer._get_answer_entries(solution, puzzle_grid)

    def test_rejects_mismatched_grid_dimensions(self):
        solution: Grid[tuple[str, int]] = Grid([[('A', 1)]])
        puzzle_grid: Grid[tuple[str | None, int | None]] = Grid([[(None, None), (None, None)]])

        with self.assertRaisesRegex(ValueError, "matching dimensions"):
            PenpaEuleroPlayer._get_answer_entries(solution, puzzle_grid)