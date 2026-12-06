import unittest

from Solvers.Board.Grid import Grid
from Solvers.Puzzles.Bricks.BricksSolver import BricksSolver


class BricksSolverTests(unittest.TestCase):
    def assert_valid_solution(self, solution):
        size = solution.rows_number
        expected_values = set(range(1, size + 1))

        for row in range(size):
            self.assertEqual(expected_values, {solution[row, column] for column in range(size)})
        for column in range(size):
            self.assertEqual(expected_values, {solution[row, column] for row in range(size)})
        for row in range(size):
            for column in range((row + 1) % 2, size - 1, 2):
                self.assertNotEqual(solution[row, column] % 2, solution[row, column + 1] % 2)

    def test_solve_and_find_another_solution(self):
        numbers_grid = Grid([
            [None, None, None],
            [None, None, None],
            [None, None, None],
        ])
        solver = BricksSolver(numbers_grid)

        solution = solver.get_solution()
        self.assertNotEqual(Grid.empty(), solution)
        self.assert_valid_solution(solution)

        other_solution = solver.get_other_solution()
        self.assertNotEqual(Grid.empty(), other_solution)
        self.assertNotEqual(solution, other_solution)
        self.assert_valid_solution(other_solution)

    def test_unsatisfiable_when_brick_has_same_parity(self):
        numbers_grid = Grid([
            [None, 1, 3],
            [None, None, None],
            [None, None, None],
        ])

        solution = BricksSolver(numbers_grid).get_solution()

        self.assertEqual(Grid.empty(), solution)

    def test_solves_with_alternating_brick_pattern(self):
        numbers_grid = Grid([
            [1, 2, 3],
            [2, 3, 1],
            [3, 1, 2],
        ])

        solver = BricksSolver(numbers_grid)
        solution = solver.get_solution()

        self.assertEqual(numbers_grid, solution)
        self.assert_valid_solution(solution)

    def test_solves_bricks_007p_clues(self):
        numbers_grid = Grid([
            [3, None, None, None, None, None, None, 9, 2],
            [2, 1, None, 6, None, 8, None, 4, None],
            [None, None, 7, None, 3, 9, None, None, 6],
            [6, None, None, 5, 2, None, 7, 8, 1],
            [None, 6, 5, None, None, None, 3, 7, None],
            [None, 5, None, None, 7, None, 1, None, None],
            [None, 4, 9, None, None, None, None, None, None],
            [None, None, None, None, None, 1, 4, None, None],
            [None, None, None, None, None, 7, 2, None, 5],
        ])

        solution = BricksSolver(numbers_grid).get_solution()

        self.assertNotEqual(Grid.empty(), solution)
        self.assert_valid_solution(solution)
        for position, clue in numbers_grid:
            if clue is not None:
                self.assertEqual(clue, solution[position])

    def test_rejects_even_sized_grid(self):
        with self.assertRaises(ValueError):
            BricksSolver(Grid([
                [None, None],
                [None, None],
            ]))


if __name__ == '__main__':
    unittest.main()