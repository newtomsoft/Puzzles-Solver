import unittest
from unittest import TestCase
from unittest.mock import patch

from ortools.sat.python import cp_model

from Solvers.Board.Grid import Grid
from Solvers.Puzzles.Norinori.NorinoriSolver import NorinoriSolver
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


class NorinoriSolverTests(TestCase):
    def test_single_cell_region_raises(self):
        with self.assertRaisesRegex(ValueError, "at least two cells"):
            NorinoriSolver(REGIONS_SINGLE_CELL)

    def test_solution_none_because_1_isolated(self):
        game_solver = NorinoriSolver(REGIONS_INFEASIBLE)
        status, solution = game_solver.solve_with_status()
        self.assertEqual(cp_model.INFEASIBLE, status)
        self.assertEqual(cp_model.INFEASIBLE, game_solver.last_status)
        self.assertTrue(solution.is_empty())

    def test_region_reduced_below_two_cells_is_infeasible(self):
        grid = Grid([
            [0, 0, 1, 1],
            [0, 0, 1, 1],
        ])
        game_solver = NorinoriSolver(grid, outside={(0, 1), (1, 0), (1, 1)})
        status, solution = game_solver.solve_with_status()
        self.assertEqual(cp_model.INFEASIBLE, status)
        self.assertTrue(solution.is_empty())

    def test_solution(self):
        solution = NorinoriSolver(REGIONS_6X6).get_solution()
        self.assertEqual(SOLUTION_6X6, solution)

    def test_solution_10x10(self):
        solution = NorinoriSolver(REGIONS_10X10).get_solution()
        self.assertEqual(SOLUTION_10X10, solution)

    def test_solution_20x20(self):
        solution = NorinoriSolver(REGIONS_20X20).get_solution()
        self.assertEqual(SOLUTION_20X20, solution)

    def test_is_unique(self):
        self.assertTrue(NorinoriSolver(REGIONS_6X6).is_unique())
        self.assertTrue(NorinoriSolver(REGIONS_10X10).is_unique())
        self.assertTrue(NorinoriSolver(REGIONS_20X20).is_unique())

    def test_is_unique_false_without_solution(self):
        game_solver = NorinoriSolver(REGIONS_INFEASIBLE)
        self.assertFalse(game_solver.is_unique())

    def test_is_unique_false_on_multiple_solutions(self):
        game_solver = NorinoriSolver(Grid([
            [0, 0],
            [0, 0],
        ]))
        self.assertFalse(game_solver.is_unique())

    def test_is_unique_returns_none_on_timeout(self):
        game_solver = NorinoriSolver(REGIONS_10X10)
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


if __name__ == '__main__':
    unittest.main()
