import unittest
from unittest import TestCase

from Solvers.Board.Grid import Grid
from Solvers.Puzzles.NumberBall.NumberBallSolver import NumberBallSolver

_ = NumberBallSolver.cell_empty
O = NumberBallSolver.cell_circle
X = NumberBallSolver.cell_cross


class NumberBallSolverTests(TestCase):

    def test_solution_5x5_1_to_3_circles_only(self):
        # Source: janko.at/Raetsel/Nanbaboru/001.a.htm
        grid = Grid([
            [_, _, _, _, _],
            [O, O, _, 1, _],
            [O, _, _, _, _],
            [_, O, _, _, 2],
            [1, O, _, _, O],
        ])
        expected_solution = Grid([
            [_, _, 2, 3, 1],
            [2, 3, _, 1, _],
            [3, _, 1, 2, _],
            [_, 1, 3, _, 2],
            [1, 2, _, _, 3],
        ])

        solver = NumberBallSolver(grid, max_number=3)
        solution = solver.get_solution()
        self.assertEqual(expected_solution, solution)
        self.assertEqual(Grid.empty(), solver.get_other_solution())

    def test_solution_5x5_1_to_3_with_cross(self):
        # Source: janko.at/Raetsel/Nanbaboru/002.a.htm
        grid = Grid([
            [1, _, O, _, _],
            [_, _, O, _, _],
            [_, 3, _, X, _],
            [_, _, _, _, O],
            [_, O, O, _, 2],
        ])
        expected_solution = Grid([
            [1, _, 2, 3, _],
            [3, _, 1, 2, _],
            [2, 3, _, _, 1],
            [_, 2, _, 1, 3],
            [_, 1, 3, _, 2],
        ])

        solver = NumberBallSolver(grid, max_number=3)
        solution = solver.get_solution()
        self.assertEqual(expected_solution, solution)
        self.assertEqual(Grid.empty(), solver.get_other_solution())

    def test_solution_6x6_1_to_3(self):
        # Source: janko.at/Raetsel/Nanbaboru/005.a.htm
        grid = Grid([
            [O, O, _, _, X, _],
            [_, _, 2, _, X, X],
            [_, _, O, _, _, _],
            [_, 3, _, X, _, O],
            [O, _, _, _, O, O],
            [_, X, _, 3, _, _],
        ])
        expected_solution = Grid([
            [1, 2, _, _, _, 3],
            [3, _, 2, 1, _, _],
            [_, 1, 3, 2, _, _],
            [_, 3, _, _, 1, 2],
            [2, _, _, _, 3, 1],
            [_, _, 1, 3, 2, _],
        ])

        solver = NumberBallSolver(grid, max_number=3)
        solution = solver.get_solution()
        self.assertEqual(expected_solution, solution)
        self.assertEqual(Grid.empty(), solver.get_other_solution())

    def test_solution_6x6_1_to_4(self):
        # Source: janko.at/Raetsel/Nanbaboru/010.a.htm
        grid = Grid([
            [_, _, 3, O, _, O],
            [_, _, O, _, _, X],
            [3, _, 4, O, X, _],
            [_, 4, _, _, X, 3],
            [_, _, _, _, 4, 2],
            [O, _, O, _, _, _],
        ])
        expected_solution = Grid([
            [_, _, 3, 4, 2, 1],
            [4, 3, 2, _, 1, _],
            [3, 2, 4, 1, _, _],
            [1, 4, _, 2, _, 3],
            [_, 1, _, 3, 4, 2],
            [2, _, 1, _, 3, 4],
        ])

        solver = NumberBallSolver(grid, max_number=4)
        solution = solver.get_solution()
        self.assertEqual(expected_solution, solution)
        self.assertEqual(Grid.empty(), solver.get_other_solution())

    def test_solution_9x9_1_to_5(self):
        # Source: janko.at/Raetsel/Nanbaboru/020.a.htm
        grid = Grid([
            [_, O, _, 3, _, _, X, _, _],
            [2, 5, _, _, 3, O, _, _, O],
            [O, O, _, _, X, _, X, _, 4],
            [1, _, O, 4, 5, O, _, _, _],
            [_, _, _, _, X, X, 1, _, _],
            [_, _, O, O, _, _, _, 3, O],
            [X, _, _, X, _, X, 3, _, _],
            [_, O, _, _, _, O, 5, 1, O],
            [4, O, _, _, _, _, _, O, _],
        ])
        expected_solution = Grid([
            [_, 1, 4, 3, 2, 5, _, _, _],
            [2, 5, _, _, 3, 4, _, _, 1],
            [3, 2, _, 5, _, 1, _, _, 4],
            [1, _, 2, 4, 5, 3, _, _, _],
            [5, _, 3, 2, _, _, 1, 4, _],
            [_, _, 5, 1, _, _, 4, 3, 2],
            [_, _, 1, _, 4, _, 3, 2, 5],
            [_, 4, _, _, _, 2, 5, 1, 3],
            [4, 3, _, _, 1, _, 2, 5, _],
        ])

        solver = NumberBallSolver(grid, max_number=5)
        solution = solver.get_solution()
        self.assertEqual(expected_solution, solution)
        self.assertEqual(Grid.empty(), solver.get_other_solution())

    def test_no_solution_conflicting_clues(self):
        grid = Grid([
            [1, 1, _],
            [_, _, _],
            [_, _, _],
        ])

        solver = NumberBallSolver(grid, max_number=2)
        self.assertEqual(Grid.empty(), solver.get_solution())
        self.assertEqual(Grid.empty(), solver.get_other_solution())

    def test_no_solution_too_many_crosses(self):
        grid = Grid([
            [X, X, _],
            [_, _, _],
            [_, _, _],
        ])

        solver = NumberBallSolver(grid, max_number=2)
        self.assertEqual(Grid.empty(), solver.get_solution())

    def test_multiple_solutions(self):
        grid = Grid([
            [_, _],
            [_, _],
        ])

        solver = NumberBallSolver(grid, max_number=2)
        first = solver.get_solution()
        second = solver.get_other_solution()
        third = solver.get_other_solution()

        self.assertFalse(first.is_empty())
        self.assertFalse(second.is_empty())
        self.assertNotEqual(first, second)
        self.assertEqual(Grid.empty(), third)

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            NumberBallSolver(Grid.empty(), max_number=1)
        with self.assertRaises(ValueError):
            NumberBallSolver(Grid([[_, _, _], [_, _, _]]), max_number=2)
        with self.assertRaises(ValueError):
            NumberBallSolver(Grid([[_, _], [_, _]]), max_number=0)
        with self.assertRaises(ValueError):
            NumberBallSolver(Grid([[_, _], [_, _]]), max_number=3)
        with self.assertRaises(ValueError):
            NumberBallSolver(Grid([[3, _], [_, _]]), max_number=2).get_solution()


if __name__ == '__main__':
    unittest.main()
