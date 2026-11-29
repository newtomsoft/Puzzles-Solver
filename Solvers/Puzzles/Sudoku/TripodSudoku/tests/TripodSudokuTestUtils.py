from collections.abc import Iterable

from Solvers.Board.Position import Position


def regions_from_walls(
    walls: Iterable[Iterable[Position]],
    rows_number: int,
    columns_number: int,
) -> list[frozenset[tuple[int, int]]]:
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
