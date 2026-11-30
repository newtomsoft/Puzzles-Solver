import unittest
from unittest import TestCase

from Solvers.Board.Grid import Grid
from Solvers.Board.Position import Position
from Solvers.Puzzles.GameSolver import GameSolver
from Solvers.Puzzles.Sudoku.Sudoku.SudokuSolver import SudokuSolver
from Solvers.Puzzles.Sudoku.Vudoku.VudokuSolver import VudokuSolver

_ = -1


class VudokuSolverTests(TestCase):
    def test_solution_9x9(self):
        grid = Grid([
            [5, 3, _, _, 7, _, _, _, _],
            [6, _, _, 1, 9, 5, _, _, _],
            [_, 9, 8, _, _, _, _, 6, _],
            [8, _, _, _, 6, _, _, _, 3],
            [4, _, _, 8, _, 3, _, _, 1],
            [7, _, _, _, 2, _, _, _, 6],
            [_, 6, _, _, _, _, 2, 8, _],
            [_, _, _, 4, 1, 9, _, _, 5],
            [_, _, _, _, 8, _, _, 7, 9],
        ])
        triplets = [
            ((0, 1), (0, 2), (1, 1)),
            ((2, 3), (2, 4), (3, 3)),
            ((4, 4), (4, 5), (5, 4)),
            ((6, 4), (7, 3), (7, 4)),
        ]
        expected_solution = Grid([
            [5, 3, 4, 6, 7, 8, 9, 1, 2],
            [6, 7, 2, 1, 9, 5, 3, 4, 8],
            [1, 9, 8, 3, 4, 2, 5, 6, 7],
            [8, 5, 9, 7, 6, 1, 4, 2, 3],
            [4, 2, 6, 8, 5, 3, 7, 9, 1],
            [7, 1, 3, 9, 2, 4, 8, 5, 6],
            [9, 6, 1, 5, 3, 7, 2, 8, 4],
            [2, 8, 7, 4, 1, 9, 6, 3, 5],
            [3, 4, 5, 2, 8, 6, 1, 7, 9],
        ])
        game = VudokuSolver(grid, triplets)

        solution = game.get_solution()
        other_solution = game.get_other_solution()

        self.assertEqual(expected_solution, solution)
        self.assertTrue(other_solution.is_empty())

    def test_triplets_restrict_solutions(self):
        grid = Grid([
            [1, _, _, _],
            [_, 4, _, _],
            [_, _, _, _],
            [_, _, _, _],
        ])
        triplets = [
            ((0, 0), (0, 1), (1, 0)),
            ((0, 2), (0, 3), (1, 3)),
            ((1, 2), (1, 3), (2, 3)),
        ]
        expected_solution = Grid([
            [1, 2, 3, 4],
            [3, 4, 2, 1],
            [2, 1, 4, 3],
            [4, 3, 1, 2],
        ])

        self.assertFalse(SudokuSolver(grid).get_other_solution().is_empty())
        self.assertEqual(expected_solution, VudokuSolver(grid, triplets).get_solution())

    def test_triplets_accept_position_objects_and_ignore_duplicates(self):
        grid = Grid([
            [1, _, _, _],
            [_, 4, _, _],
            [_, _, _, _],
            [_, _, _, _],
        ])
        triplets = [
            (Position(0, 0), Position(0, 1), Position(1, 0)),
            (Position(0, 2), Position(0, 3), Position(1, 3)),
            (Position(1, 2), Position(1, 3), Position(2, 3)),
        ]
        expected_solution = Grid([
            [1, 2, 3, 4],
            [3, 4, 2, 1],
            [2, 1, 4, 3],
            [4, 3, 1, 2],
        ])
        game = VudokuSolver(grid, triplets + triplets[:1])

        self.assertEqual(expected_solution, game.get_solution())

    def test_inconsistent_triplet_returns_empty_grid(self):
        grid = Grid([
            [1, 2, _, _],
            [4, _, _, _],
            [_, _, _, _],
            [_, _, _, _],
        ])
        game = VudokuSolver(grid, [((0, 0), (0, 1), (1, 0))])

        self.assertTrue(game.get_solution().is_empty())

    def test_triplet_must_be_in_same_2x2_square(self):
        grid = Grid([[-1] * 4 for _ in range(4)])

        with self.assertRaises(ValueError) as context:
            VudokuSolver(grid, [((0, 0), (0, 1), (0, 2))])

        self.assertEqual("A Vudoku triplet must be in the same 2x2 square", str(context.exception))

    def test_triplet_must_have_three_coordinates(self):
        grid = Grid([[-1] * 4 for row in range(4)])

        with self.assertRaises(ValueError) as context:
            VudokuSolver(grid, [((0, 0), (0, 1))])

        self.assertEqual("A Vudoku triplet must contain exactly three coordinates", str(context.exception))

    def test_triplet_cannot_repeat_a_coordinate(self):
        grid = Grid([[-1] * 4 for row in range(4)])

        with self.assertRaises(ValueError) as context:
            VudokuSolver(grid, [((0, 0), (0, 1), (0, 0))])

        self.assertEqual("A Vudoku triplet cannot repeat a coordinate", str(context.exception))

    def test_coordinate_must_be_inside_the_grid(self):
        grid = Grid([[-1] * 4 for _ in range(4)])

        with self.assertRaises(ValueError) as context:
            VudokuSolver(grid, [((3, 3), (3, 4), (4, 3))])

        self.assertEqual("Vudoku coordinates must be inside the grid", str(context.exception))

    def test_coordinate_cannot_be_an_outside_cell(self):
        grid = Grid([
            [_, 2, 3, 4],
            [3, 4, 1, 2],
            [_, _, _, _],
            [_, _, _, _],
        ])
        grid.set_value(Position(0, 0), GameSolver.cell_outside)

        with self.assertRaises(ValueError) as context:
            VudokuSolver(grid, [((0, 0), (0, 1), (1, 0))])

        self.assertEqual("Vudoku coordinates cannot be outside cells", str(context.exception))


if __name__ == "__main__":
    unittest.main()
