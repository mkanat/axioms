"""The three plain-text modes of Universal Online Judge problem 679."""

from __future__ import annotations

from itertools import combinations
from math import comb

from .digits import require
from .walks import receive, send

VERTICES = 100
LEVELS = 16
WIDTH = 4425


def write_graph(word: str) -> None:
    """Turn every input bit into a graph and report one-based unordered pairs."""
    require(len(word) == WIDTH and set(word) <= {"0", "1"}, "Expected 4425 bits")
    graph = send(VERTICES, LEVELS, int(word, 2))
    print(sum(row.bit_count() for row in graph) // 2)
    for i, j in combinations(range(VERTICES), 2):
        if graph[i] >> j & 1:
            print(i + 1, j + 1)


def read_graph() -> str:
    """Recover all bits, preserving initial zeros after arbitrary relabeling."""
    num = int(input())
    require(0 <= num <= comb(VERTICES, 2), "Edge count out of bounds")
    rows = [0] * VERTICES
    for _ in range(num):
        a, b = (int(x) - 1 for x in input().split())
        require(0 <= a < VERTICES and 0 <= b < VERTICES and a != b, "Invalid edge")
        require((rows[a] >> b & 1) == 0, "Duplicate edge")
        rows[a] |= 1 << b
        rows[b] |= 1 << a
    message = receive(tuple(rows), LEVELS)
    require(message < 1 << WIDTH, "Unused message")
    return f"{message:0{WIDTH}b}"


def main() -> None:
    """Select the length, graph writer or message reader."""
    match input().strip():
        case "N":
            print(WIDTH)
        case "A":
            write_graph(input().strip())
        case "B":
            print(read_graph())
        case _:
            raise ValueError("Expected N, A, or B")


if __name__ == "__main__":
    main()
