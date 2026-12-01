import unittest
from unittest import TestCase

from Solvers.Board.Grid import Grid
from Solvers.Puzzles.SlashPack.SlashPackSolver import SlashPackCellType, SlashPackSolver

EMPTY = SlashPackCellType.NONE
BACKSLASH = SlashPackCellType.BACKSLASH
SLASH = SlashPackCellType.SLASH


class SlashPackSolverTests(TestCase):
    def test_solution_sample(self):
        grid = Grid([
            [1, 2, None, 3, None, 1],
            [None, None, 3, None, None, None],
            [1, None, None, None, 2, None],
            [None, 2, None, None, None, 3],
            [2, None, None, None, None, None],
            [None, None, 1, None, 3, None],
        ])
        expected_solution = Grid([
            [EMPTY, EMPTY, BACKSLASH, EMPTY, EMPTY, EMPTY],
            [SLASH, BACKSLASH, EMPTY, BACKSLASH, EMPTY, EMPTY],
            [EMPTY, EMPTY, BACKSLASH, SLASH, EMPTY, SLASH],
            [BACKSLASH, EMPTY, EMPTY, BACKSLASH, SLASH, EMPTY],
            [EMPTY, BACKSLASH, SLASH, BACKSLASH, SLASH, BACKSLASH],
            [EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY],
        ])

        solver = SlashPackSolver(grid)
        solution = solver.get_solution()

        self.assertEqual(expected_solution, solution)

    def test_solution_is_unique(self):
        grid = Grid([
            [1, 2, None, 3, None, 1],
            [None, None, 3, None, None, None],
            [1, None, None, None, 2, None],
            [None, 2, None, None, None, 3],
            [2, None, None, None, None, None],
            [None, None, 1, None, 3, None],
        ])

        solver = SlashPackSolver(grid)
        solver.get_solution()

        self.assertEqual(Grid.empty(), solver.get_other_solution())

    def test_question_mark_replaces_number(self):
        grid = Grid([
            ['?', 2, None, 3, None, 1],
            [None, None, 3, None, None, None],
            [1, None, None, None, 2, None],
            [None, 2, None, None, None, 3],
            [2, None, None, None, None, None],
            [None, None, 1, None, 3, None],
        ])
        expected_solution = Grid([
            [EMPTY, EMPTY, BACKSLASH, EMPTY, EMPTY, EMPTY],
            [SLASH, BACKSLASH, EMPTY, BACKSLASH, EMPTY, EMPTY],
            [EMPTY, EMPTY, BACKSLASH, SLASH, EMPTY, SLASH],
            [BACKSLASH, EMPTY, EMPTY, BACKSLASH, SLASH, EMPTY],
            [EMPTY, BACKSLASH, SLASH, BACKSLASH, SLASH, BACKSLASH],
            [EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY],
        ])

        solver = SlashPackSolver(grid)
        solution = solver.get_solution()

        self.assertEqual(expected_solution, solution)

    def test_single_region(self):
        grid = Grid([
            [1, 2],
            [3, 4],
        ])
        expected_solution = Grid([
            [EMPTY, EMPTY],
            [EMPTY, EMPTY],
        ])

        solver = SlashPackSolver(grid)

        self.assertEqual(expected_solution, solver.get_solution())

    def test_grid_without_number(self):
        grid = Grid([
            [None, None],
            [None, None],
        ])

        with self.assertRaises(ValueError) as context:
            SlashPackSolver(grid)

        self.assertEqual('The grid must contain at least one number', str(context.exception))

    def test_unequal_number_counts(self):
        grid = Grid([
            [1, 2],
            [1, None],
        ])

        with self.assertRaises(ValueError) as context:
            SlashPackSolver(grid)

        self.assertEqual('Each number must appear the same number of times', str(context.exception))


if __name__ == '__main__':
    unittest.main()
