import unittest
from unittest import TestCase

from Solvers.Board.Grid import Grid
from Solvers.Board.Position import Position
from Solvers.Puzzles.Sudoku.TripodSudoku.TripodSudokuSolver import TripodSudokuSolver

_ = -1


def _regions_from_walls(walls, rows_number, columns_number):
    remaining = {(r, c) for r in range(rows_number) for c in range(columns_number)}
    barriers = {tuple(sorted((position.r, position.c) for position in wall)) for wall in walls}
    regions = []

    while remaining:
        start = next(iter(remaining))
        remaining.remove(start)
        stack = [start]
        region = set()
        while stack:
            row, column = stack.pop()
            region.add((row, column))
            for neighbor in ((row + 1, column), (row - 1, column), (row, column + 1), (row, column - 1)):
                if neighbor in remaining and tuple(sorted(((row, column), neighbor))) not in barriers:
                    remaining.remove(neighbor)
                    stack.append(neighbor)
        regions.append(frozenset(region))

    return regions


class TripodSudokuSolverTests(TestCase):
    def test_solution_5x5(self):
        grid = Grid([
            [4, _, 5, _, _],
            [_, _, _, _, 3],
            [_, _, _, _, _],
            [1, _, _, _, _],
            [_, _, 1, _, 4],
        ])
        tripod_points = {(0, 4), (1, 0), (2, 0), (2, 3), (3, 2), (3, 3), (4, 5), (5, 2)}
        expected_solution = Grid([
            [4, 3, 5, 2, 1],
            [2, 5, 4, 1, 3],
            [5, 1, 3, 4, 2],
            [1, 4, 2, 3, 5],
            [3, 2, 1, 5, 4],
        ])
        game = TripodSudokuSolver(grid, tripod_points)

        solution, walls = game.get_solution()
        other_solution, other_walls = game.get_other_solution()

        self.assertEqual(expected_solution, solution)
        self.assertEqual(17, len(walls))
        self.assertTrue(other_solution.is_empty())
        self.assertEqual(set(), other_walls)

    def test_solution_6x6(self):
        grid = Grid([
            [_, 2, _, 4, _, _],
            [2, _, _, 5, _, _],
            [_, _, _, _, _, _],
            [_, _, _, _, _, _],
            [_, _, _, _, 3, _],
            [6, _, _, _, _, _],
        ])
        tripod_points = {(0, 2), (1, 0), (1, 3), (3, 0), (3, 4), (3, 6), (4, 1), (4, 4), (5, 6), (6, 4)}
        expected_solution = Grid([
            [1, 2, 3, 4, 5, 6],
            [2, 3, 4, 5, 6, 1],
            [3, 4, 5, 6, 1, 2],
            [4, 5, 6, 1, 2, 3],
            [5, 6, 1, 2, 3, 4],
            [6, 1, 2, 3, 4, 5],
        ])
        game = TripodSudokuSolver(grid, tripod_points)

        solution, walls = game.get_solution()
        other_solution, other_walls = game.get_other_solution()

        self.assertEqual(expected_solution, solution)
        self.assertEqual(30, len(walls))
        self.assertTrue(other_solution.is_empty())
        self.assertEqual(set(), other_walls)

    def test_solution_9x9(self):
        grid = Grid([
            [_, _, _, _, _, _, 7, 8, 9],
            [2, _, _, _, 6, 7, _, 9, 1],
            [_, 4, _, 6, 7, _, _, 1, 2],
            [4, _, _, 7, 8, 9, _, 2, 3],
            [5, _, _, _, 9, _, 2, 3, 4],
            [6, 7, _, _, 1, _, 3, 4, _],
            [7, 8, 9, _, _, _, _, _, _],
            [8, 9, _, 2, _, 4, _, 6, _],
            [9, _, 2, _, _, _, 6, _, _],
        ])
        tripod_points = {
            (0, 1), (0, 2), (2, 1), (3, 1), (3, 8), (3, 9), (4, 1), (4, 9),
            (5, 1), (5, 9), (6, 1), (6, 9), (7, 9), (8, 0), (8, 2), (8, 9),
        }
        expected_solution = Grid([
            [(r + c) % 9 + 1 for c in range(9)] for r in range(9)
        ])

        solution, walls = TripodSudokuSolver(grid, tripod_points).get_solution()

        self.assertEqual(expected_solution, solution)
        self.assertTrue(walls)

    def test_solution_regions(self):
        grid = Grid([
            [4, _, 5, _, _],
            [_, _, _, _, 3],
            [_, _, _, _, _],
            [1, _, _, _, _],
            [_, _, 1, _, 4],
        ])
        tripod_points = {(0, 4), (1, 0), (2, 0), (2, 3), (3, 2), (3, 3), (4, 5), (5, 2)}
        expected_regions = {
            frozenset({(0, 0), (0, 1), (0, 2), (0, 3), (1, 3)}),
            frozenset({(0, 4), (1, 4), (2, 3), (2, 4), (3, 4)}),
            frozenset({(1, 0), (1, 1), (1, 2), (2, 1), (2, 2)}),
            frozenset({(2, 0), (3, 0), (3, 1), (4, 0), (4, 1)}),
            frozenset({(3, 2), (3, 3), (4, 2), (4, 3), (4, 4)}),
        }
        solution, walls = TripodSudokuSolver(grid, tripod_points).get_solution()

        self.assertEqual(expected_regions, set(_regions_from_walls(walls, solution.rows_number, solution.columns_number)))

    def test_solution_returns_region_walls(self):
        grid = Grid([
            [4, _, 5, _, _],
            [_, _, _, _, 3],
            [_, _, _, _, _],
            [1, _, _, _, _],
            [_, _, 1, _, 4],
        ])
        tripod_points = {(0, 4), (1, 0), (2, 0), (2, 3), (3, 2), (3, 3), (4, 5), (5, 2)}
        expected_walls = {
            frozenset((Position(0, 0), Position(1, 0))),
            frozenset((Position(0, 1), Position(1, 1))),
            frozenset((Position(0, 2), Position(1, 2))),
            frozenset((Position(0, 3), Position(0, 4))),
            frozenset((Position(1, 0), Position(2, 0))),
            frozenset((Position(1, 2), Position(1, 3))),
            frozenset((Position(1, 3), Position(1, 4))),
            frozenset((Position(1, 3), Position(2, 3))),
            frozenset((Position(2, 0), Position(2, 1))),
            frozenset((Position(2, 1), Position(3, 1))),
            frozenset((Position(2, 2), Position(2, 3))),
            frozenset((Position(2, 2), Position(3, 2))),
            frozenset((Position(2, 3), Position(3, 3))),
            frozenset((Position(3, 1), Position(3, 2))),
            frozenset((Position(3, 3), Position(3, 4))),
            frozenset((Position(3, 4), Position(4, 4))),
            frozenset((Position(4, 1), Position(4, 2))),
        }

        solution, walls = TripodSudokuSolver(grid, tripod_points).get_solution()

        self.assertEqual(expected_walls, walls)

    def test_tripod_points_accept_position_objects(self):
        grid = Grid([
            [4, _, 5, _, _],
            [_, _, _, _, 3],
            [_, _, _, _, _],
            [1, _, _, _, _],
            [_, _, 1, _, 4],
        ])
        tripod_points = {Position(r, c) for r, c in [(0, 4), (1, 0), (2, 0), (2, 3), (3, 2), (3, 3), (4, 5), (5, 2)]}
        expected_solution = Grid([
            [4, 3, 5, 2, 1],
            [2, 5, 4, 1, 3],
            [5, 1, 3, 4, 2],
            [1, 4, 2, 3, 5],
            [3, 2, 1, 5, 4],
        ])

        solution, walls = TripodSudokuSolver(grid, tripod_points).get_solution()

        self.assertEqual(expected_solution, solution)
        self.assertTrue(walls)

    def test_tripod_point_outside_grid(self):
        grid = Grid([[_, _], [_, _]])

        with self.assertRaises(ValueError) as context:
            TripodSudokuSolver(grid, {(3, 0)})

        self.assertEqual("Tripod points must be grid vertices", str(context.exception))

    def test_tripod_point_on_corner(self):
        grid = Grid([[_, _], [_, _]])

        with self.assertRaises(ValueError) as context:
            TripodSudokuSolver(grid, {(0, 0)})

        self.assertEqual("A tripod point cannot be a grid corner", str(context.exception))

    def test_inconsistent_tripod_points_have_no_solution(self):
        grid = Grid([
            [_, _, _],
            [_, _, _],
            [_, _, _],
        ])
        tripod_points = {(r, c) for r in range(4) for c in range(4) if (r, c) not in {(0, 0), (0, 3), (3, 0), (3, 3)}}

        solution, walls = TripodSudokuSolver(grid, tripod_points).get_solution()

        self.assertTrue(solution.is_empty())
        self.assertEqual(set(), walls)


if __name__ == '__main__':
    unittest.main()
