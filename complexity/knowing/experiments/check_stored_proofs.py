"""Replay the directed search and test local resolution replacements.

Take every binary formula on three variables with two distinct variables
per clause. All obstructions for a factor of three fit on these variables.
We use a one-query phase at each level to expose the base cases.
"""

from __future__ import annotations

from collections import Counter
from itertools import combinations, product
from typing import TYPE_CHECKING

from .check import equal, require
from .check_containers import clone, differs
from .check_sat_bits import signs
from .prefix_proofs import Proof
from .resolution import encode, normalize, replay

if TYPE_CHECKING:
    from collections.abc import Iterable

    from .books import Clause

type Vertex = tuple[int, int]
type Entry = tuple[Vertex, frozenset[Vertex]]
type Table = tuple[int, ...]
type Message = tuple[frozenset[Vertex], int]

VARIABLES = (1, 2, 3)
PAIRS = tuple(combinations(VARIABLES, 2))
PATTERNS = tuple(tuple(signs(t)) for t in PAIRS)
MASKS = range(16)


def tag(c: Clause) -> Vertex:
    """Name a singleton by its variable pair and a one-hot sign mask."""
    i = PAIRS.index(tuple(map(abs, c)))
    return i, 1 << PATTERNS[i].index(c)


def expand(record: Iterable[Vertex]) -> Table:
    """Read every clause of every recorded bundle."""
    masks = [0] * len(PAIRS)
    for i, a in record:
        masks[i] |= a
    return tuple(masks)


def materialize(table: Table) -> tuple[Clause, ...]:
    """Print a set of clauses in canonical order."""
    return tuple(
        c
        for i, row in enumerate(PATTERNS)
        for j, c in enumerate(row)
        if table[i] >> j & 1
    )


def rules() -> list[Entry]:
    """Two clauses become opposite units after falsifying the target."""
    edges = []
    for row in PATTERNS:
        for target in row:
            z = next(v for v in VARIABLES if v not in map(abs, target))
            for a, b in product(target, repeat=2):
                left = tag(tuple(sorted((a, z), key=abs)))
                right = tag(tuple(sorted((b, -z), key=abs)))
                donors = expand((left, right))
                group = frozenset((i, w) for i, w in enumerate(donors) if w)
                edges.append((tag(target), group))
    return edges


RULES = rules()


def search(table: Table) -> tuple[set[Vertex], frozenset[Vertex]]:
    """Query only donors. A singleton target may be deleted without querying."""
    live = {(i, b) for i in range(len(PAIRS)) for b in MASKS if b}
    record: set[Vertex] = set()
    for r in (1, 2):
        while edges := [
            (t, e) for t, e in RULES if t in live and e <= live and len(e) == r
        ]:
            for _ in range(r):
                counts = Counter(v for _, e in edges for v in e)
                x = min(counts, key=lambda v: (-counts[v], v))
                i, b = x
                if table[i] & b != b:
                    live.remove(x)
                    break
                record.add(x)
                edges = [(t, e - {x}) for t, e in edges if x in e]
            else:
                live.difference_update(t for t, _ in edges)
    return live, frozenset(record)


def options(live: set[Vertex], i: int) -> list[int]:
    """All bundles with every nonempty subbundle still live."""
    return [b for b in MASKS if all((i, a) in live for a in MASKS if a and a & b == a)]


def compress(table: Table) -> Message:
    """Write the remaining choices as one mixed-radix integer."""
    live, record = search(table)
    z = 0
    for i, entry in enumerate(table):
        have = sum(1 << j for j in range(4) if (i, 1 << j) in live)
        choices = options(live, i)
        z = z * len(choices) + choices.index(entry & have)
    return record, z


def read(message: Message) -> Table:
    """Recover the same queries using only the recorded positive answers."""
    record, z = message
    saved = expand(record)
    live, replayed = search(saved)
    equal(replayed, record)
    out = list(saved)
    for i in reversed(range(len(PAIRS))):
        choices = options(live, i)
        z, j = divmod(z, len(choices))
        out[i] |= choices[j]
    equal(z, 0)
    return tuple(out)


def falsify(c: Clause, rows: Iterable[Clause]) -> tuple[Clause, ...]:
    """Drop satisfied clauses and strike false literals."""
    return normalize(
        tuple(x for x in d if x not in c) for d in rows if not any(-x in c for x in d)
    )


def check_all() -> None:
    """Test every encoder input and every local replacement certificate."""
    removed = queries = 0
    for t in product(MASKS, repeat=len(PAIRS)):
        m = compress(t)
        recovered = read(m)
        equal(search(t)[0], search(expand(m[0]))[0])
        old, new = set(materialize(t)), set(materialize(recovered))
        require(new <= old)
        for c in old - new:
            h = Proof(falsify(c, new))
            v = next(x for x in VARIABLES if x not in map(abs, c))
            h.resolve((v,), (-v,), v)
            replay(h.cnf, encode(tuple(h.lines)))
            removed += 1
        queries += 1
    require(removed)
    print(f"{queries:,} formulas, {removed:,} three-line replacements")


def triangle(c: Clause, left: Clause, right: Clause) -> bool:
    """Change the center when both exclusive signs disagree."""
    k = len(c)
    x = (*left, -right[-1])
    y = right
    pivot = x[-1]
    moved = -c[-2] in left and -c[-1] in right
    if moved:
        x, c, pivot = c, (*left, right[-1]), c[-1]
    swap = differs(c, x) | differs(c, y)
    require(len(swap) < k)
    rows = [clone(c, {i}, k + 1) for i in sorted(swap)]
    rows.extend(clone(t, differs(c, t), k + 1) for t in (x, y))
    supports = {frozenset(map(abs, t)) for t in [c, *rows]}
    equal(len(supports), len(rows) + 1)
    a, b = (falsify(c, [t])[0] for t in rows[-2:])
    proof = Proof(falsify(c, rows))
    d = proof.resolve(a, b, pivot)
    for i in d:
        d = proof.resolve(d, (-i,), i)
    equal(d, ())
    equal(len(proof.lines), 2 * len(swap) + 3)
    replay(proof.cnf, encode(tuple(proof.lines)))
    return moved


def check_triangles() -> None:
    """Replay all signed obstructions up to width five."""
    tested = moved = 0
    for k in range(2, 6):
        center = tuple(range(1, k + 1))
        for c, x, y in product(
            signs(center), signs(center[:-1]), signs((*center[:-2], k, k + 1))
        ):
            moved += int(triangle(c, x, y))
            tested += 1
    print(f"{tested:,} triangle proofs, {moved:,} changes of center")


if __name__ == "__main__":
    check_all()
    check_triangles()
