from unittest import TestCase

from Solvers.Board.Grid import Grid
from Solvers.Puzzles.MultipleSnakes.MultipleSnakesSolver import MultipleSnakesSolver


def grid(*rows: str) -> Grid[int]:
    return Grid[int]([[int(cell == "■") for cell in row] for row in rows])


class MultipleSnakesSolverTests(TestCase):
    examples = {
        "MSNK-3-003P": (
            grid(
                "·········■",
                "··········",
                "·■········",
                "········■·",
                "··········",
                "··········",
                "······■···",
                "··········",
                "··········",
                "■·····■···",
            ),
            [4, 1, 4, 3, -1, 5, 4, 2, 4, 4],
            [5, 4, -1, -1, -1, 3, -1, -1, 6, -1],
            grid(
                "······■■■■",
                "······■···",
                "■■···■■···",
                "■····■··■·",
                "■····■■·■■",
                "■■■···■··■",
                "··■···■·■■",
                "··■·····■·",
                "·■■····■■·",
                "■■····■■··",
            ),
        ),
        "MSNK-3-008P": (
            grid(
                "······■···",
                "··········",
                "··········",
                "··■······■",
                "·····■····",
                "··········",
                "·■········",
                "··········",
                "··········",
                "·········■",
            ),
            [5, 5, 1, -1, 3, -1, 5, -1, -1, 7],
            [-1, -1, 7, -1, 5, 7, -1, -1, 4, 2],
            grid(
                "■■■··■■···",
                "■·■■■■····",
                "■·········",
                "■■■·····■■",
                "····■■··■·",
                "····■··■■·",
                "·■■·■■·■··",
                "··■··■·■··",
                "··■··■·■··",
                "··■■■■·■■■",
            ),
        ),
        "MSNK-4-009P": (
            grid(
                "··■·■···■·",
                "··········",
                "··········",
                "··········",
                "··········",
                "··········",
                "··········",
                "·····■····",
                "··········",
                "·■····■···",
            ),
            [-1, -1, 5, -1, 2, 5, -1, 6, -1, -1],
            [-1, -1, 4, 5, -1, -1, 5, -1, 9, -1],
            grid(
                "··■·■■■·■·",
                "··■···■·■·",
                "··■■··■·■■",
                "···■■■■··■",
                "········■■",
                "■■■■····■·",
                "■··■····■·",
                "■■·■■■··■·",
                "·■······■·",
                "·■····■■■·",
            ),
        ),
        "MSNK-4-004P": (
            grid(
                "■·········",
                "··········",
                "·········■",
                "··········",
                "·········■",
                "·■·····■··",
                "··········",
                "··········",
                "··········",
                "··■·······",
            ),
            [-1, -1, -1, -1, -1, -1, 4, 4, 7, 1],
            [4, -1, -1, -1, -1, 8, 3, 5, 2, -1],
            grid(
                "■····■■■··",
                "■····■·■■■",
                "■····■···■",
                "■■■■·■····",
                "···■·■···■",
                "·■·■·■■■·■",
                "·■■■·····■",
                "·····■■■·■",
                "··■■■■·■■■",
                "··■·······",
            ),
        ),
        "MSNK-5-005P": (
            grid(
                "·····■····",
                "··········",
                "··········",
                "·····■····",
                "··■·······",
                "·········■",
                "·■···■····",
                "··········",
                "··········",
                "··········",
            ),
            [5, -1, 3, 5, -1, -1, 3, 2, 2, -1],
            [-1, 3, 6, 2, -1, -1, -1, -1, -1, -1],
            grid(
                "····■■·■■■",
                "■■■■■··■·■",
                "■······■·■",
                "■····■■■·■",
                "■■■······■",
                "·········■",
                "·■■··■····",
                "··■··■····",
                "··■··■····",
                "··■■■■····",
            ),
        ),
        "MSNK-4-014P": (
            grid(
                "··········",
                "■·········",
                "···■······",
                "·····■····",
                "········■·",
                "··········",
                "··········",
                "··········",
                "····■·····",
                "··■·······",
            ),
            [-1, -1, 3, 6, 2, -1, -1, -1, 5, -1],
            [-1, 3, 3, -1, -1, 3, -1, 4, -1, 5],
            grid(
                "■■■■■■■■··",
                "■······■··",
                "···■··■■··",
                "■■■■·■■···",
                "■·······■·",
                "■·······■■",
                "■········■",
                "■········■",
                "■···■■■··■",
                "■■■···■■■■",
            ),
        ),
        "MSNK-3-013P": (
            grid(
                "····■····■",
                "··········",
                "··········",
                "··········",
                "··········",
                "········■·",
                "·····■····",
                "■·········",
                "···■······",
                "··········",
            ),
            [-1, 2, -1, 6, 2, 3, 7, 2, 2, -1],
            [2, -1, 1, 6, -1, 6, 2, -1, -1, 4],
            grid(
                "····■■■■·■",
                "·······■·■",
                "·······■·■",
                "···■■■·■■■",
                "···■·■····",
                "···■·■··■·",
                "■■■■·■·■■·",
                "■······■··",
                "···■···■··",
                "···■■■■■··",
            ),
        ),
    }

    def _assert_solution_for_example(self, name: str):
        endpoints, row_sums, column_sums, expected = self.examples[name]
        solver = MultipleSnakesSolver(endpoints, row_sums, column_sums)

        solution = solver.get_solution()
        other_solution = solver.get_other_solution()
        self.assertIn(expected, (solution, other_solution))

    def _assert_forced_solution(self, endpoints, row_sums, column_sums, expected, is_valid: bool):
        solver = MultipleSnakesSolver(endpoints, row_sums, column_sums)
        solver._add_constraints()

        grid_vars = solver._grid_vars
        assert grid_vars is not None
        for position, value in expected:
            solver._model.add(grid_vars[position] == value)

        solution = solver._compute_solution()
        if is_valid:
            self.assertEqual(expected, solution)
        else:
            self.assertTrue(solution.is_empty())

    def test_msnk_3_003p(self):
        self._assert_solution_for_example("MSNK-3-003P")

    def test_msnk_3_008p(self):
        self._assert_solution_for_example("MSNK-3-008P")

    def test_msnk_4_009p(self):
        self._assert_solution_for_example("MSNK-4-009P")

    def test_msnk_4_004p(self):
        self._assert_solution_for_example("MSNK-4-004P")

    def test_msnk_5_005p(self):
        self._assert_solution_for_example("MSNK-5-005P")

    def test_msnk_4_014p(self):
        self._assert_solution_for_example("MSNK-4-014P")

    def test_msnk_3_013p(self):
        self._assert_solution_for_example("MSNK-3-013P")

    def test_rejects_two_diagonal_cells_without_orthogonal_connection(self):
        self._assert_forced_solution(
            grid("····", "■···", "····", "··■·"),
            [3, 3, 2, 1],
            [1, 2, 3, 3],
            grid("·■■■", "■■·■", "··■■", "··■·"),
            False,
        )

    def test_allows_three_diagonal_block_cells_as_a_turn(self):
        self._assert_forced_solution(
            grid("■···", "····", "····", "···■"),
            [1, 3, 1, 2],
            [2, 1, 3, 1],
            grid("■···", "■■■·", "··■·", "··■■"),
            True,
        )

    def test_requires_an_even_number_of_endpoints(self):
        with self.assertRaises(ValueError):
            MultipleSnakesSolver(grid("■·", "··"), [-1, -1], [-1, -1])
