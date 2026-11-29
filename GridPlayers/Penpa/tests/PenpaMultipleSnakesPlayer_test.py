from unittest import TestCase

from Solvers.Board.Grid import Grid
from Solvers.Board.Position import Position
from GridPlayers.Penpa.PenpaMultipleSnakesPlayer import PenpaMultipleSnakesPlayer


class PenpaMultipleSnakesPlayerTests(TestCase):
    def test_orders_each_snake_from_one_endpoint_to_the_other(self):
        solution = Grid([
            [1, 1, 1],
            [0, 0, 0],
            [1, 1, 1],
        ])
        endpoints = Grid([
            [1, 0, 1],
            [0, 0, 0],
            [1, 0, 1],
        ])

        paths = PenpaMultipleSnakesPlayer._get_snake_paths(solution, endpoints)

        self.assertEqual([
            [Position(0, 0), Position(0, 1), Position(0, 2)],
            [Position(2, 0), Position(2, 1), Position(2, 2)],
        ], paths)

    def test_rejects_a_branched_snake(self):
        solution = Grid([
            [0, 1, 0],
            [1, 1, 1],
            [0, 1, 0],
        ])
        endpoints = Grid([
            [0, 1, 0],
            [1, 0, 1],
            [0, 1, 0],
        ])

        with self.assertRaises(ValueError):
            PenpaMultipleSnakesPlayer._get_snake_paths(solution, endpoints)