"""Try to bypass the cuts of Theorem 6B and solve the resulting matching matrices."""

from __future__ import annotations

from collections import defaultdict, deque
from itertools import pairwise, product
from random import Random
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterator

type Vertex = tuple[int, int]
type Arc = tuple[Vertex, Vertex]
type Time = tuple[int, int]
type Matrix = list[set[int]]
type Blocks = dict[Time, tuple[tuple[int, int], ...]]

SEED = 75991


def address(b: int) -> int:
    """Sum the quotients after dropping zero or more trailing bits."""
    return 2 * b - b.bit_count()


def vertices(k: int, v: int, a: int) -> Iterator[Vertex]:
    """Follow the entrance, jump to the word and erase the word and phase."""
    for i in range(k + 1):
        yield i, v >> (k - i)
    for i in range(k + 1):
        yield k + i + 1, v + address(a >> i)
    for i in range(1, k + 1):
        yield 2 * k + 1 + i, v >> i


def path(k: int, v: int, a: int) -> list[Arc]:
    """One arc from each layer to the next."""
    return list(pairwise(vertices(k, v, a)))


def remove(k: int, v: int, a: int) -> set[Arc]:
    """Remove the earlier siblings and the current innermost returning arc."""
    cut = {path(k, v, a)[k + 1]}
    for r in range(k):
        if v >> r & 1:
            earlier = path(k, (v >> r ^ 1) << r, a)
            cut.update((earlier[k - 1 - r], earlier[2 * k + 1 + r]))
        if a >> r & 1:
            earlier = path(k, v, (a >> r ^ 1) << r)
            cut.add(earlier[k + 1 + r])
    return cut


def _scan(k: int, first: dict[Arc, int], cuts: dict[Arc, list[int]]) -> None:
    """Search all stages in parallel, one bit per time, in layer order."""
    reached: dict[Vertex, int] = defaultdict(int)
    reached[(0, 0)] = (1 << (1 << (2 * k))) - 1
    for x, y in sorted(first):
        start = first[(x, y)]
        # From the first appearance through the end, except while cut.
        times = (reached[x] >> start) << start
        if (x, y) in cuts:
            lo, hi = cuts[(x, y)]
            times &= ~(((1 << (hi - lo + 1)) - 1) << lo)
        reached[y] |= times
    bad = reached[(3 * k + 1, 0)]
    if bad:
        raise ArithmeticError(f"Unfinished route at {k}, step {bad.bit_length() - 1}")


def audit(k: int) -> int:
    """Check each stage, including the last use of every removed arc."""
    size = 1 << k
    first: dict[Arc, int] = {}
    last: dict[Arc, int] = {}
    cuts: dict[Arc, list[int]] = {}
    for t, (v, a) in enumerate(product(range(size), repeat=2)):
        for x, y in path(k, v, a):
            width = size + 1 + (2 * (size >> (x[0] - k - 1)) if x[0] > k else 0)
            if x[0] + 1 != y[0] or not 0 <= x[1] < width:
                raise ArithmeticError(f"Invalid address on {x},{y}")
            first.setdefault((x, y), t)
            last[(x, y)] = t
    for t, (v, a) in enumerate(product(range(size), repeat=2)):
        cut = remove(k, v, a)
        if len(cut) > 3 * k + 1 or any(not first[e] <= last[e] <= t for e in cut):
            raise ArithmeticError(f"Bad cut at {k},{t}")
        for e in cut:
            interval = cuts.setdefault(e, [t, t - 1])
            if interval[1] != t - 1:
                raise ArithmeticError(f"Nonconsecutive cut for {e}")
            interval[1] = t
    _scan(k, first, cuts)
    return size * size


def perfect(g: Matrix) -> bool:
    """Maximum matching by breadth-first augmentations from each new row."""
    owner: dict[int, int] = {}
    for start in range(len(g)):
        todo = deque([start])
        prev: dict[int, tuple[int, int]] = {}
        while todo:
            i = todo.popleft()
            for j in g[i]:
                if j not in owner:
                    owner[j] = i
                    while i != start:
                        i, old = prev[i]
                        owner[old] = i
                    break
                child = owner[j]
                if child not in prev and child != start:
                    prev[child] = i, j
                    todo.append(child)
            else:
                continue
            break
        else:
            return False
    return True


def blocks(m: int, times: list[Time], rng: Random) -> tuple[Blocks, Blocks]:
    """Independent permutations and unions of one row and one column per time."""
    good: Blocks = {}
    bad: Blocks = {}
    for t in times:
        good[t] = tuple(enumerate(rng.sample(range(m), m)))
        a, b = rng.randrange(m), rng.randrange(m)
        bad[t] = tuple(
            (i, j) for i, j in product(range(m), repeat=2) if i == a or j == b
        )
    return good, bad


def draw(
    k: int, m: int, times: list[Time], rng: Random
) -> Iterator[tuple[Matrix, Matrix]]:
    """Include the identity return block, omitting only unused isolated vertices."""
    paths = {t: path(k, *t) for t in times}
    last = {e: t for t in times for e in paths[t]}
    labels = sorted({v for e in last for v in e})
    starts = {v: m * i for i, v in enumerate(labels)}
    good, bad = blocks(m, times, rng)
    live: set[Arc] = set()
    for t in times:
        live.update(paths[t])
        before = [{i} if i >= m else set() for i in range(len(labels) * m)]
        for i in range(m):
            before[-m + i].add(i)
        after = [row.copy() for row in before]
        for e in live:
            u, v = map(starts.__getitem__, e)
            j = last[e]
            for a, b in good[j] if j >= t else bad[j]:
                before[u + a].add(v + b)
            for a, b in good[j] if j > t else bad[j]:
                after[u + a].add(v + b)
        yield before, after


def matrices(k: int) -> int:
    """Test the two square graphs independently of the cut calculation."""
    rng = Random(SEED + k)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - reproducible graph samples
    times = list(product(range(1 << k), range(1 << k)))
    m = 2 * (3 * k + 1) + 1
    old = None
    for t, (p, d) in zip(times, draw(k, m, times, rng), strict=True):
        if old is not None and any(not a <= b for a, b in zip(old, p, strict=True)):
            raise ArithmeticError(f"An edge was lost between changes at {t}")
        if not perfect(p) or perfect(d):
            raise ArithmeticError(f"Unexpected matching answer at {t}")
        old = d
    return 2 * len(times)
