import base64
import zlib
from unittest import TestCase

from Solvers.Board.Grid import Grid
from GridProviders.Penpa.PenpaTripodSudokuGridProvider import PenpaTripodSudokuGridProvider
from Solvers.Puzzles.Sudoku.TripodSudoku.TripodSudokuSolver import TripodSudokuSolver

_SORTED_PUZZLES_GRIDS = [
    (
        "TSUD-2-002P",
        [(22, 6), (25, 4), (26, 1), (32, 1), (33, 2), (34, 3), (35, 5), (42, 5), (47, 3),
         (55, 2), (62, 3), (63, 4), (64, 6), (67, 2), (75, 3), (77, 4)],
        [115, 125, 135, 141, 147, 151, 153, 154, 157, 174],
        [(0, 4), (1, 4), (2, 4), (3, 0), (3, 6), (4, 0), (4, 2), (4, 3), (4, 6), (6, 3)],
        [(0, 1, 1, 1), (0, 2, 1, 2), (0, 3, 0, 4), (0, 3, 1, 3), (1, 0, 1, 1),
         (1, 2, 2, 2), (1, 3, 1, 4), (1, 3, 2, 3), (2, 0, 2, 1), (2, 0, 3, 0),
         (2, 1, 2, 2), (2, 3, 2, 4), (2, 4, 3, 4), (2, 5, 3, 5), (3, 0, 4, 0),
         (3, 1, 3, 2), (3, 1, 4, 1), (3, 2, 4, 2), (3, 3, 4, 3), (3, 4, 4, 4),
         (3, 5, 4, 5), (4, 2, 4, 3), (5, 2, 5, 3)],
    ),
    (
        "TSUD-3-013P",
        [(22, 1), (23, 6), (35, 4), (36, 6), (42, 3), (43, 2), (45, 5), (53, 4), (57, 2),
         (63, 5), (65, 2), (66, 1), (74, 4)],
        [112, 115, 116, 132, 144, 152, 164, 165, 167, 172],
        [(0, 1), (0, 4), (0, 5), (2, 1), (3, 3), (4, 1), (5, 3), (5, 4), (5, 6), (6, 1)],
        [(0, 0, 0, 1), (0, 2, 1, 2), (0, 3, 0, 4), (0, 4, 0, 5), (1, 0, 1, 1),
         (1, 1, 1, 2), (1, 1, 2, 1), (1, 2, 1, 3), (1, 3, 1, 4), (1, 4, 1, 5),
         (2, 0, 2, 1), (2, 2, 2, 3), (2, 3, 2, 4), (2, 3, 3, 3), (2, 4, 2, 5),
         (3, 0, 3, 1), (3, 1, 4, 1), (3, 2, 3, 3), (3, 4, 3, 5), (3, 4, 4, 4),
         (4, 0, 4, 1), (4, 1, 4, 2), (4, 2, 4, 3), (4, 2, 5, 2), (4, 3, 4, 4),
         (4, 3, 5, 3), (4, 4, 5, 4), (4, 5, 5, 5), (5, 0, 5, 1)],
    ),
    (
        "TSUD-3-003P",
        [(22, 3), (23, 5), (24, 6), (27, 2), (34, 1), (35, 3), (37, 5), (42, 6), (44, 5),
         (55, 6), (56, 4), (65, 1), (67, 3), (77, 6)],
        [112, 115, 134, 135, 141, 145, 147, 154, 172, 175],
        [(0, 1), (0, 4), (2, 3), (2, 4), (3, 0), (3, 4), (3, 6), (4, 3), (6, 1), (6, 4)],
        [(0, 0, 0, 1), (0, 3, 0, 4), (1, 0, 1, 1), (1, 1, 2, 1), (1, 2, 2, 2),
         (1, 3, 1, 4), (1, 3, 2, 3), (2, 0, 3, 0), (2, 1, 3, 1), (2, 2, 2, 3),
         (2, 3, 2, 4), (2, 4, 3, 4), (2, 5, 3, 5), (3, 1, 3, 2), (3, 2, 3, 3),
         (3, 2, 4, 2), (3, 3, 3, 4), (4, 1, 5, 1), (4, 2, 4, 3), (4, 2, 5, 2),
         (4, 3, 4, 4), (5, 0, 5, 1), (5, 3, 5, 4)],
    ),
    (
        "TSUD-5-010P",
        [(22, 3), (25, 5), (27, 4), (34, 4), (36, 5), (46, 3), (54, 6), (55, 3), (62, 2), (65, 4)],
        [114, 115, 135, 147, 151, 152, 153, 154, 157, 174],
        [(0, 3), (0, 4), (2, 4), (3, 6), (4, 0), (4, 1), (4, 2), (4, 3), (4, 6), (6, 3)],
        [(0, 1, 1, 1), (0, 2, 0, 3), (0, 2, 1, 2), (0, 3, 0, 4), (1, 0, 1, 1),
         (1, 2, 2, 2), (1, 3, 1, 4), (1, 3, 2, 3), (2, 0, 2, 1), (2, 1, 2, 2),
         (2, 3, 2, 4), (2, 4, 3, 4), (2, 5, 3, 5), (3, 0, 3, 1), (3, 0, 4, 0),
         (3, 1, 3, 2), (3, 1, 4, 1), (3, 2, 4, 2), (3, 3, 4, 3), (3, 4, 4, 4),
         (3, 5, 4, 5), (4, 2, 4, 3), (5, 2, 5, 3)],
    ),
]


def _build_url(clues, dots, size=6):
    number_layer = ",".join(f'"{index}":["{value}",1,"1"]' for index, value in clues)
    symbol_layer = ",".join(f'"{index}":[2,"circle_SS",1]' for index in dots)
    state = (
        "{zR:{z_:[]},zU:{z_:[]},z8:{z_:[]},zS:{},"
        f"zN:{{{number_layer}}},z1:{{}},zY:{{{symbol_layer}}},"
        "zF:{},z2:{},zT:[],z3:[],zD:[],z0:[],z5:[],zL:{},zE:{},zW:{},zC:{},z4:{},z6:[],z7:[]}"
    )
    data = "\n".join((f"square,{size},{size},38,0,1,1", "[]", "[]", state))
    compressor = zlib.compressobj(wbits=-15)
    compressed_data = compressor.compress(data.encode("utf-8")) + compressor.flush()
    puzzle_data = base64.b64encode(compressed_data).decode("ascii")
    return f"https://swaroopg92.github.io/penpa-edit/#m=solve&p={puzzle_data}"


def _wall_keys(walls):
    return {
        tuple(coordinate
              for position in sorted(wall, key=lambda item: (item.r, item.c))
              for coordinate in (position.r, position.c))
        for wall in walls
    }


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


def _is_connected(cells):
    remaining = set(cells)
    if not remaining:
        return False

    stack = [next(iter(remaining))]
    visited = set(stack)
    while stack:
        row, column = stack.pop()
        for neighbor in ((row + 1, column), (row - 1, column), (row, column + 1), (row, column - 1)):
            if neighbor in remaining and neighbor not in visited:
                visited.add(neighbor)
                stack.append(neighbor)
    return visited == remaining


class PenpaTripodSudokuGridProviderTests(TestCase):
    def test_decodes_tripod_points_and_clues(self):
        _, clues, dots, expected_points, _ = _SORTED_PUZZLES_GRIDS[0]

        grid, tripod_points = PenpaTripodSudokuGridProvider.get_grid_from_url(_build_url(clues, dots))

        self.assertEqual(Grid([
            [6, -1, -1, 4, 1, -1],
            [1, 2, 3, 5, -1, -1],
            [5, -1, -1, -1, -1, 3],
            [-1, -1, -1, 2, -1, -1],
            [3, 4, 6, -1, -1, 2],
            [-1, -1, -1, 3, -1, 4],
        ]), grid)
        self.assertEqual(expected_points, sorted(tripod_points))

    def test_decodes_all_sorted_puzzles_grids(self):
        for name, clues, dots, expected_points, _ in _SORTED_PUZZLES_GRIDS:
            with self.subTest(name=name):
                grid, tripod_points = PenpaTripodSudokuGridProvider.get_grid_from_url(_build_url(clues, dots))

                self.assertEqual(6, grid.rows_number)
                self.assertEqual(6, grid.columns_number)
                self.assertEqual(len(clues), sum(value != -1 for _, value in grid))
                self.assertEqual(expected_points, sorted(tripod_points))

    def test_decoded_grid_is_solvable(self):
        for name, clues, dots, _, _ in _SORTED_PUZZLES_GRIDS:
            with self.subTest(name=name):
                grid, tripod_points = PenpaTripodSudokuGridProvider.get_grid_from_url(_build_url(clues, dots))
                game = TripodSudokuSolver(grid, tripod_points)

                solution, walls = game.get_solution()
                other_solution, other_walls = game.get_other_solution()

                self.assertFalse(solution.is_empty())
                self.assertTrue(walls)
                self.assertTrue(other_solution.is_empty())
                self.assertEqual(set(), other_walls)

    def test_regions_match_official_solutions(self):
        for name, clues, dots, _, expected_walls in _SORTED_PUZZLES_GRIDS:
            with self.subTest(name=name):
                grid, tripod_points = PenpaTripodSudokuGridProvider.get_grid_from_url(_build_url(clues, dots))
                game = TripodSudokuSolver(grid, tripod_points)

                solution, walls = game.get_solution()

                self.assertEqual(set(expected_walls), _wall_keys(walls))
                regions = _regions_from_walls(walls, solution.rows_number, solution.columns_number)
                self.assertEqual(6, len(regions))
                for cells in regions:
                    self.assertEqual(6, len(cells))
                    self.assertEqual(list(range(1, 7)), sorted(solution[row, column] for row, column in cells))
                    self.assertTrue(_is_connected(cells))

    def test_follows_solve_online_link(self):
        self.assertEqual(
            "https://tinyurl.com/TSUD-2-002P",
            PenpaTripodSudokuGridProvider.get_solve_online_url(
                '<a href="https://tinyurl.com/TSUD-2-002P">Solve Online</a>',
                "https://sortedpuzzles.com/tripod-sudoku-tsud-2-002p/",
            ),
        )

    def test_rejects_urls_without_penpa_data(self):
        with self.assertRaises(ValueError):
            PenpaTripodSudokuGridProvider.get_grid_from_url("https://swaroopg92.github.io/penpa-edit/")
