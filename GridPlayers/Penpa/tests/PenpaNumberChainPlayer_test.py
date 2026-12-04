from unittest import IsolatedAsyncioTestCase, TestCase
from unittest.mock import AsyncMock, Mock, patch

from Solvers.Board.Grid import Grid
from Solvers.Puzzles.NumberChain.NumberChainSolver import NumberChainSolver
from GridPlayers.Base.PlayStatus import PlayStatus
from GridPlayers.Base.PlaywrightPlayer import PlaywrightPlayer
from GridPlayers.Penpa.PenpaNumberChainPlayer import PenpaNumberChainPlayer


class PenpaNumberChainPlayerTests(IsolatedAsyncioTestCase):
    async def test_enters_the_solution_in_the_penpa_line_layer(self):
        puzzle_grid = Grid([
            [1, 2, 1],
            [4, 3, 1],
            [5, 6, 7],
        ])
        solution = NumberChainSolver(puzzle_grid).get_solution()
        page = Mock()
        page.url = "https://swaroopg92.github.io/penpa-edit/#m=solve&p=test"
        page.video = None
        page.wait_for_selector = AsyncMock()
        page.evaluate = AsyncMock(return_value=True)
        browser = Mock()
        browser.pages = [page]
        player = PenpaNumberChainPlayer(browser)

        with (
            patch.object(PlaywrightPlayer, "close", new_callable=AsyncMock),
            patch(
                "GridPlayers.Penpa.PenpaNumberChainPlayer.PenpaNumberChainGridProvider.get_grid_from_url",
                return_value=puzzle_grid,
            ),
        ):
            status = await player.play(solution)

        self.assertIs(status, PlayStatus.SUCCESS)
        self.assertEqual(
            [(16, 17), (17, 24), (23, 24), (23, 30), (30, 31), (31, 32)],
            page.evaluate.await_args.args[1],
        )
        self.assertIn("pu.pu_a.line", page.evaluate.await_args.args[0])


class PenpaNumberChainAnswerEntriesTests(TestCase):
    def test_maps_the_reference_solution_to_penpa_line_segments(self):
        puzzle_grid = Grid([
            [1, 2, 3, 14, 3],
            [11, 6, 11, 8, 12],
            [14, 5, 2, 11, 9],
            [8, 13, 10, 4, 7],
            [2, 10, 13, 1, 15],
        ])
        solution = NumberChainSolver(puzzle_grid).get_solution()

        self.assertEqual([
            (20, 21), (21, 30), (23, 24), (23, 32), (24, 33),
            (30, 39), (32, 41), (33, 42), (39, 48), (41, 50),
            (42, 51), (48, 49), (49, 50), (51, 60),
        ], PenpaNumberChainPlayer._get_answer_entries(solution, puzzle_grid))

    def test_rejects_mismatched_grid_dimensions(self):
        puzzle_grid = Grid([[1, 2, 3]])
        solution = NumberChainSolver(Grid([
            [1, 2, 1],
            [4, 3, 1],
            [5, 6, 7],
        ])).get_solution()

        with self.assertRaisesRegex(ValueError, "matching dimensions"):
            PenpaNumberChainPlayer._get_answer_entries(solution, puzzle_grid)


if __name__ == "__main__":
    import unittest

    unittest.main()
