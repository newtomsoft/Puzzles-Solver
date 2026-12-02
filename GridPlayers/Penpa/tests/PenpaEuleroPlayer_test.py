from unittest import TestCase

from Solvers.Board.Grid import Grid
from GridPlayers.Penpa.PenpaEuleroPlayer import PenpaEuleroPlayer


class PenpaEuleroPlayerTests(TestCase):
    def test_maps_complete_pairs_to_each_penpa_cell(self):
        solution: Grid[tuple[str, int]] = Grid([
            [("A", 1), ("B", 2)],
            [("B", 2), ("A", 1)],
        ])
        puzzle_grid: Grid[tuple[str | None, int | None]] = Grid([
            [("A", None), (None, 2)],
            [(None, None), (None, None)],
        ])

        self.assertEqual([
            (0, 0, "A1"),
            (0, 1, "B2"),
            (1, 0, "B2"),
            (1, 1, "A1"),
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
