import unittest
from unittest import TestCase
from unittest.mock import patch

from ortools.sat.python import cp_model

from Solvers.Board.Grid import Grid
from Solvers.Puzzles.Norinori.NorinoriEdgeSolver import NorinoriEdgeSolver
from Solvers.Puzzles.Norinori.tests.norinori_puzzles import (
    REGIONS_6X6,
    REGIONS_10X10,
    REGIONS_20X20,
    REGIONS_INFEASIBLE,
    REGIONS_SINGLE_CELL,
    SOLUTION_6X6,
    SOLUTION_10X10,
    SOLUTION_20X20,
)


class NorinoriEdgeSolverTests(TestCase):
    def test_single_cell_region_raises(self):
        with self.assertRaisesRegex(ValueError, "at least two cells"):
            NorinoriEdgeSolver(REGIONS_SINGLE_CELL)

    def test_solution(self):
        solution = NorinoriEdgeSolver(REGIONS_6X6).get_solution()
        self.assertEqual(SOLUTION_6X6, solution)

    def test_solution_10x10(self):
        solution = NorinoriEdgeSolver(REGIONS_10X10).get_solution()
        self.assertEqual(SOLUTION_10X10, solution)

    def test_solution_20x20(self):
        solution = NorinoriEdgeSolver(REGIONS_20X20).get_solution()
        self.assertEqual(SOLUTION_20X20, solution)

    def test_solution_with_hint(self):
        solution = NorinoriEdgeSolver(REGIONS_20X20).get_solution(SOLUTION_20X20)
        self.assertEqual(SOLUTION_20X20, solution)

    def test_is_unique(self):
        self.assertTrue(NorinoriEdgeSolver(REGIONS_6X6).is_unique())
        self.assertTrue(NorinoriEdgeSolver(REGIONS_10X10).is_unique())
        self.assertTrue(NorinoriEdgeSolver(REGIONS_20X20).is_unique())

    def test_is_unique_false_on_multiple_solutions(self):
        game_solver = NorinoriEdgeSolver(Grid([
            [0, 0],
            [0, 0],
        ]))
        self.assertFalse(game_solver.is_unique())

    def test_is_unique_false_without_solution(self):
        game_solver = NorinoriEdgeSolver(REGIONS_INFEASIBLE)
        status, solution = game_solver.solve_with_status()
        self.assertEqual(cp_model.INFEASIBLE, status)
        self.assertTrue(solution.is_empty())
        self.assertFalse(game_solver.is_unique())

    def test_is_unique_returns_none_on_timeout(self):
        game_solver = NorinoriEdgeSolver(REGIONS_10X10)
        real_solve = cp_model.CpSolver.solve
        call_count = 0

        def solve(solver, model, *args, **kwargs):
            nonlocal call_count
            call_count += 1
            if call_count == 1:
                return real_solve(solver, model, *args, **kwargs)
            return cp_model.UNKNOWN

        with patch.object(cp_model.CpSolver, "solve", new=solve):
            self.assertIsNone(game_solver.is_unique())

    def test_get_other_solution(self):
        game_solver = NorinoriEdgeSolver(Grid([
            [0, 0],
            [0, 0],
        ]))
        solution = game_solver.get_solution()
        other_solution = game_solver.get_other_solution()
        self.assertFalse(solution.is_empty())
        self.assertFalse(other_solution.is_empty())
        self.assertNotEqual(solution, other_solution)

    def test_get_other_solution_is_empty_on_unique_puzzle(self):
        game_solver = NorinoriEdgeSolver(REGIONS_10X10)
        game_solver.get_solution()
        self.assertTrue(game_solver.get_other_solution().is_empty())

    def test_region_reduced_below_two_cells_is_infeasible(self):
        grid = Grid([
            [0, 0, 1, 1],
            [0, 0, 1, 1],
        ])
        game_solver = NorinoriEdgeSolver(grid, outside={(0, 1), (1, 0), (1, 1)})
        status, solution = game_solver.solve_with_status()
        self.assertEqual(cp_model.INFEASIBLE, status)
        self.assertTrue(solution.is_empty())


if __name__ == '__main__':
    unittest.main()
