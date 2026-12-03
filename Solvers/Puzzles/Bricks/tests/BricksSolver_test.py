import unittest

from Solvers.Board.Grid import Grid
from Solvers.Puzzles.Bricks.BricksSolver import BricksSolver


class BricksSolverTests(unittest.TestCase):
    def assert_valid_solution(self, solution, regions_grid):
        size = solution.rows_number
        expected_values = set(range(1, size + 1))

        for row in range(size):
            self.assertEqual(expected_values, {solution[row, column] for column in range(size)})
        for column in range(size):
            self.assertEqual(expected_values, {solution[row, column] for row in range(size)})
        for region in regions_grid.get_regions().values():
            parities = {solution[position] % 2 for position in region}
            self.assertEqual({0, 1}, parities)

    def test_solve_and_find_another_solution(self):
        numbers_grid = Grid([
            [None, None],
            [None, None],
        ])
        regions_grid = Grid([
            [0, 0],
            [1, 1],
        ])
        solver = BricksSolver(numbers_grid, regions_grid)

        solution = solver.get_solution()
        self.assertNotEqual(Grid.empty(), solution)
        self.assert_valid_solution(solution, regions_grid)

        other_solution = solver.get_other_solution()
        self.assertNotEqual(Grid.empty(), other_solution)
        self.assertNotEqual(solution, other_solution)
        self.assert_valid_solution(other_solution, regions_grid)

    def test_unsatisfiable_when_brick_has_same_parity(self):
        numbers_grid = Grid([
            [1, 3, 2, 4],
            [3, 2, 4, 1],
            [2, 4, 1, 3],
            [4, 1, 3, 2],
        ])
        regions_grid = Grid([
            [0, 0, 1, 1],
            [2, 2, 3, 3],
            [4, 4, 5, 5],
            [6, 6, 7, 7],
        ])

        solution = BricksSolver(numbers_grid, regions_grid).get_solution()

        self.assertEqual(Grid.empty(), solution)

    def test_accepts_cells_outside_bricks(self):
        numbers_grid = Grid([
            [1, 2, 3],
            [2, 3, 1],
            [3, 1, 2],
        ])
        regions_grid = Grid([
            [3, 0, 4],
            [1, 0, 2],
            [1, 5, 2],
        ])

        solver = BricksSolver(numbers_grid, regions_grid)
        solution = solver.get_solution()

        self.assertEqual(numbers_grid, solution)

    def test_rejects_regions_larger_than_a_brick(self):
        numbers_grid = Grid([
            [None, None, None],
            [None, None, None],
            [None, None, None],
        ])
        regions_grid = Grid([
            [0, 0, 0],
            [1, 2, 3],
            [4, 5, 6],
        ])

        with self.assertRaises(ValueError):
            BricksSolver(numbers_grid, regions_grid)


if __name__ == '__main__':
    unittest.main()