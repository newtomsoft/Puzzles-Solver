from collections import defaultdict

from Solvers.Board.Position import Position


def build_edges(
    rows_number: int,
    columns_number: int,
    outside: frozenset[tuple[int, int]] = frozenset(),
) -> tuple[list[tuple[Position, Position]], dict[tuple[int, int], list[int]]]:
    """Build the undirected edges of the grid (right and down neighbours only)."""
    edges: list[tuple[Position, Position]] = []
    edges_by_cell: dict[tuple[int, int], list[int]] = defaultdict(list)

    for r in range(rows_number):
        for c in range(columns_number):
            if (r, c) in outside:
                continue
            for neighbor in (Position(r, c + 1), Position(r + 1, c)):
                if not (0 <= neighbor.r < rows_number and 0 <= neighbor.c < columns_number):
                    continue
                if (neighbor.r, neighbor.c) in outside:
                    continue
                index = len(edges)
                edges.append((Position(r, c), neighbor))
                edges_by_cell[(r, c)].append(index)
                edges_by_cell[(neighbor.r, neighbor.c)].append(index)

    return edges, dict(edges_by_cell)


def adjacent_edge_pairs(
    edges: list[tuple[Position, Position]],
    edges_by_cell: dict[tuple[int, int], list[int]],
    rows_number: int,
    columns_number: int,
    outside: frozenset[tuple[int, int]] = frozenset(),
) -> set[tuple[int, int]]:
    """Return pairs of distinct edges without common cell but edge-adjacent."""
    pairs: set[tuple[int, int]] = set()

    for (r, c), edge_indexes in edges_by_cell.items():
        for neighbor in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
            if not (0 <= neighbor[0] < rows_number and 0 <= neighbor[1] < columns_number):
                continue
            if neighbor in outside:
                continue
            for edge_index in edge_indexes:
                for other_index in edges_by_cell.get(neighbor, ()):
                    if edge_index >= other_index:
                        continue
                    first = edges[edge_index]
                    second = edges[other_index]
                    if first[0] in second or first[1] in second:
                        continue
                    pairs.add((edge_index, other_index))

    return pairs
