from collections.abc import Iterable, Sequence
from itertools import permutations

from Solvers.Board.Grid import Grid
from Solvers.Board.Position import Position
from Solvers.Puzzles.Sudoku.SudokuBaseSolver import SudokuBaseSolver
from Utils.utils import is_perfect_square

Coordinate = tuple[int, int] | Position


class VudokuSolver(SudokuBaseSolver):
    def __init__(self, grid: Grid, triplets: Iterable[Sequence[Coordinate]]):
        super().__init__(grid)
        if not is_perfect_square(self.rows_number) and self.rows_number != 6 and self.rows_number != 12:
            raise ValueError("Sudoku subgrid must have size n x n or 3x2 or 4x3")
        self._init_sub_squares()
        self._triplets = self._normalize_triplets(triplets)
        self._validate_triplets()

    @staticmethod
    def _as_coordinate(coordinate: Coordinate) -> tuple[int, int]:
        if isinstance(coordinate, Position):
            return coordinate.r, coordinate.c
        row, column = coordinate
        return row, column

    @classmethod
    def _normalize_triplets(cls, triplets: Iterable[Sequence[Coordinate]]) -> list[tuple[tuple[int, int], ...]]:
        normalized = set()
        for triplet in triplets:
            positions = tuple(cls._as_coordinate(coordinate) for coordinate in triplet)
            if len(positions) != 3:
                raise ValueError("A Vudoku triplet must contain exactly three coordinates")
            normalized.add(tuple(sorted(positions)))
        return sorted(normalized)

    def _validate_triplets(self):
        for triplet in self._triplets:
            if len(set(triplet)) != 3:
                raise ValueError("A Vudoku triplet cannot repeat a coordinate")
            rows = {row for row, _ in triplet}
            columns = {column for _, column in triplet}
            if len(rows) != 2 or len(columns) != 2 or max(rows) - min(rows) != 1 or max(columns) - min(columns) != 1:
                raise ValueError("A Vudoku triplet must be in the same 2x2 square")
            for row, column in triplet:
                if not (0 <= row < self.rows_number and 0 <= column < self.columns_number):
                    raise ValueError("Vudoku coordinates must be inside the grid")
                if (row, column) in self._outside:
                    raise ValueError("Vudoku coordinates cannot be outside cells")

    def _add_specific_constraints(self):
        self._add_distinct_in_sub_squares_constraints()
        allowed = self._allowed_assignments()
        for triplet in self._triplets:
            variables = [self._grid_vars[Position(row, column)] for row, column in triplet]
            self._model.add_allowed_assignments(variables, allowed)

    def _allowed_assignments(self) -> list[tuple[int, int, int]]:
        assignments = set()
        for first in range(1, self.rows_number + 1):
            for second in range(first, self.rows_number + 1):
                total = first + second
                if total > self.rows_number:
                    break
                assignments.update(permutations((first, second, total)))
        return sorted(assignments)
