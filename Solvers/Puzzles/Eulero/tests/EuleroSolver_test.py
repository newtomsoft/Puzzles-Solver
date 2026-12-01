from unittest import TestCase

from Solvers.Board.Grid import Grid
from Solvers.Puzzles.Eulero.EuleroSolver import EuleroSolver


class EuleroSolverTests(TestCase):
    def test_solves_the_eulero_example(self):
        grid: Grid[tuple[str | None, int | None]] = Grid([
            [(None, None), (None, None), ("A", None), (None, None), ("C", None)],
            [("A", None), (None, 1), ("E", 3), (None, None), (None, None)],
            [(None, None), ("B", 2), (None, 5), (None, 3), (None, None)],
            [(None, None), (None, None), (None, None), (None, None), (None, None)],
            [("D", None), (None, None), (None, None), (None, None), (None, None)],
        ])
        expected = Grid([
            [("B", 3), ("D", 4), ("A", 2), ("E", 1), ("C", 5)],
            [("A", 5), ("C", 1), ("E", 3), ("D", 2), ("B", 4)],
            [("E", 4), ("B", 2), ("D", 5), ("C", 3), ("A", 1)],
            [("C", 2), ("E", 5), ("B", 1), ("A", 4), ("D", 3)],
            [("D", 1), ("A", 3), ("C", 4), ("B", 5), ("E", 2)],
        ])

        solver = EuleroSolver(grid)

        self.assertEqual(expected, solver.get_solution())
        self.assertEqual(Grid.empty(), solver.get_other_solution())

    def test_finds_a_different_solution_when_the_grid_is_underdetermined(self):
        grid: Grid[tuple[str | None, int | None]] = Grid([[(None, None) for _ in range(3)] for _ in range(3)])
        solver = EuleroSolver(grid)

        solution = solver.get_solution()
        other_solution = solver.get_other_solution()

        self.assertNotEqual(Grid.empty(), solution)
        self.assertNotEqual(Grid.empty(), other_solution)
        self.assertNotEqual(solution, other_solution)
        self._assert_valid_solution(solution)
        self._assert_valid_solution(other_solution)

    def test_returns_empty_grid_for_inconsistent_clues(self):
        grid: Grid[tuple[str | None, int | None]] = Grid([
            [("A", None), ("A", None)],
            [(None, None), (None, None)],
        ])

        self.assertEqual(Grid.empty(), EuleroSolver(grid).get_solution())

    def test_rejects_non_square_grid(self):
        with self.assertRaisesRegex(ValueError, "non-empty square"):
            EuleroSolver(Grid([[(None, None), (None, None), (None, None)]]))

    def test_rejects_clues_outside_the_grid_symbols(self):
        with self.assertRaisesRegex(ValueError, "letters must match"):
            EuleroSolver(Grid([[("B", None)]]))

        with self.assertRaisesRegex(ValueError, "digits must match"):
            EuleroSolver(Grid([[(None, 2)]]))

    def _assert_valid_solution(self, grid: Grid[tuple[str, int]]) -> None:
        size = grid.rows_number
        for row in grid.matrix:
            self.assertEqual(size, len({letter for letter, _ in row}))
            self.assertEqual(size, len({digit for _, digit in row}))
        for column in range(size):
            self.assertEqual(size, len({grid.value(row, column)[0] for row in range(size)}))
            self.assertEqual(size, len({grid.value(row, column)[1] for row in range(size)}))
        self.assertEqual(size * size, len(set(grid.values)))