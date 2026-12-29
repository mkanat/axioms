"""Generate paired, consistent inference problems without using any solver."""
# ruff: file-ignore[suspicious-non-cryptographic-random-usage]  # Seeded experiments.

from __future__ import annotations

import csv
from dataclasses import dataclass
from hashlib import sha256
from itertools import combinations, pairwise
from random import Random
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

type Point = int | tuple[Point, Point]
type Query = tuple[Point, Point, Point]
type Decision = tuple[Point, Point, Point, int]
type Row = tuple[int, int, int, int]


@dataclass
class Case:
    """Each reference is either the entire answer set or one known witness."""

    facts: list[Decision]
    questions: list[Query]
    reference: list[frozenset[int]]
    complete: bool = False


def words(path: Path) -> list[Row]:
    """Read the fixed Space AI demo snapshot, identifying bare senses as in words.py."""
    if (
        sha256(path.read_bytes()).hexdigest()
        != "8270b21d95264df22c3a6060451da59fb669c695cd200510a46359d985888b64"
    ):
        raise ValueError("Expected space-ai words.csv from f2d6e7a")
    labels: dict[str, int] = {}

    def label(word: str) -> int:
        return labels.setdefault(word.removesuffix("[1]"), len(labels))

    signs = {"FIRST": -1, "EQUAL": 0, "SECOND": 1}
    with path.open(encoding="utf-8", newline="") as f:
        return [
            (
                label(r["subject"]),
                label(r["first"]),
                label(r["second"]),
                signs[r["similarity"]],
            )
            for r in csv.DictReader(f)
        ]


def holdout(seed: int, rows: list[Row]) -> Case:
    """Resample rows conditionally on one fixed corpus."""
    training = rows.copy()
    Random(seed).shuffle(training)
    held = training[:3000]
    return Case(
        list(training[3000:]),
        [(p, a, b) for p, a, b, _ in held],
        [frozenset({v}) for *_, v in held],
    )


def _sign(x: int) -> int:
    return (x > 0) - (x < 0)


def _tree(group: list[int]) -> Point:
    if len(group) == 1:
        return group[0]
    mid = len(group) // 2
    return _tree(group[:mid]), _tree(group[mid:])


def ordered(seed: int, *, width: int = 0, count: int) -> Case:
    """Adjacent local comparisons fix every Entity answer, including ties.

    Any symmetric off-diagonal ranking works by perturbing a regular simplex.
    For Collections, three blocks plant questions with proofs across subjects.
    """
    rng = Random(seed)
    n = 30 if width else 96
    scores = [[0] * n for _ in range(n)]
    # Within block 1, ranks exceed every 1-2 rank, which in turn exceeds
    # all internal ranks of block 2. Block 0 favors 1 over 2.
    levels = ((2, 0, 4), (0, 4, 2), (4, 2, 0))
    for i, j in combinations(range(n), 2):
        tier = levels[i // 10][j // 10] if width else 0
        scores[i][j] = scores[j][i] = 100 * tier + rng.randrange(100)
    facts: list[Decision] = []
    for p, dist in enumerate(scores):
        neighbors = [i for i in range(n) if i != p]
        rng.shuffle(neighbors)
        neighbors.sort(key=dist.__getitem__)
        facts.extend(
            (p, a, b, _sign(dist[a] - dist[b])) for a, b in pairwise(neighbors)
        )
    rng.shuffle(facts)
    questions: list[Query] = []
    reference: list[frozenset[int]] = []
    if not width:
        for _ in range(count):
            p, a, b = rng.sample(range(n), 3)
            questions.append((p, a, b))
            reference.append(frozenset({_sign(scores[p][a] - scores[p][b])}))
        return Case(facts, questions, reference, complete=True)
    for i in range(count):
        if i % 2:
            p = rng.randrange(10)
            left = rng.sample(range(10, 20), width)
            right = rng.sample(range(20, 30), width)
        else:
            p, *members = rng.sample(range(n), 1 + 2 * width)
            left, right = members[:width], members[width:]
        if rng.randrange(2):
            left, right = right, left

        # Distance to an equal-weight centroid, scaled by width squared.
        def score(anchor: int, items: list[int]) -> int:
            return width * sum(scores[anchor][a] for a in items) - sum(
                scores[a][b] for a, b in combinations(items, 2)
            )

        questions.append((p, _tree(left), _tree(right)))
        reference.append(frozenset({_sign(score(p, left) - score(p, right))}))
    return Case(facts, questions, reference)


def _random_decisions(rng: Random, ids: list[int], count: int) -> list[Decision]:
    # Distinct integer locations, scaled to make depth-two midpoints exact.
    coords = {
        i: (4 * (v % 11), 4 * (v // 11))
        for i, v in zip(ids, rng.sample(range(121), len(ids)), strict=True)
    }

    def position(p: Point) -> tuple[int, int]:
        if isinstance(p, int):
            return coords[p]
        x, y = position(p[0])
        u, v = position(p[1])
        return (x + u) // 2, (y + v) // 2

    def squared(p: Point, q: Point) -> int:
        x, y = position(p)
        u, v = position(q)
        return (x - u) ** 2 + (y - v) ** 2

    facts: list[Decision] = []
    while len(facts) < count:
        p, a, b = rng.sample(ids, 3)
        # The three roots contain distinct individual representatives.
        parts: list[Point] = [p, a, b]
        for idx, base in enumerate((p, a, b)):
            if rng.randrange(3) == 0:
                continue
            other = rng.choice([i for i in ids if i != base])
            parts[idx] = (base, other)
            if rng.randrange(2):
                parts[idx] = (base, parts[idx])
        s, x, y = parts

        # Pairs with reversed members denote the same participant.
        def key(t: Point) -> str:
            if isinstance(t, int):
                return str(t)
            return str(sorted(map(key, t)))

        if len({key(s), key(x), key(y)}) < 3:
            continue
        row = (s, x, y, _sign(squared(s, x) - squared(s, y)))
        if row not in facts:
            facts.append(row)
    return facts


def mixed(seed: int, *, partial: bool) -> Case:
    """Generate connected arbitrary cases and two-answer cases with irrelevant evidence."""
    rng = Random(seed)
    if not partial:
        facts = _random_decisions(rng, list(range(4)), 8)
        p, a, b, v = facts.pop()
        return Case(facts, [(p, a, b)], [frozenset({v})])
    # Map the three participants of the paper's example through the same
    # sequence of midpoint operations. This preserves every comparison.
    ids = rng.sample(range(7), 7)
    a, b, c, d, *others = ids
    depth = rng.randint(1, 4)

    def nested(x: Point, level: int) -> Point:
        return (nested(x, level - 1), d) if level else x

    first, second, third = nested(a, depth), nested(b, depth), nested((a, c), depth)
    facts = _random_decisions(rng, others, 6)
    facts.insert(rng.randrange(7), (first, second, third, 0))
    if rng.randrange(2):
        return Case(facts, [(b, a, c)], [frozenset({-1, 0})], complete=True)
    return Case(facts, [(b, c, a)], [frozenset({0, 1})], complete=True)


def implications(rows: list[Row]) -> list[Row]:
    """Collect genuine two-step same-subject inferences absent from the input."""
    out: dict[tuple[int, int], dict[int, int]] = {}
    recorded = set()
    for p, a, b, v in rows:
        recorded.add((p, min(a, b), max(a, b)))
        if v <= 0:
            out.setdefault((p, a), {})[b] = v
        if v >= 0:
            out.setdefault((p, b), {})[a] = -v
    return sorted(
        {
            (p, a, c, min(first, second))
            for (p, a), neighbors in out.items()
            for b, first in neighbors.items()
            for c, second in out.get((p, b), {}).items()
            if c != a and (p, min(a, c), max(a, c)) not in recorded
        }
    )


def implied(seed: int, rows: list[Row], pool: list[Row]) -> Case:
    """Randomize alternatives and sample known inferences from the full index."""
    rng = Random(seed)
    questions: list[Query] = []
    expected: list[frozenset[int]] = []
    for p, a, b, v in rng.sample(pool, 3000):
        flip = rng.randrange(2)
        questions.append((p, b, a) if flip else (p, a, b))
        expected.append(frozenset({-v if flip else v}))
    return Case(list(rows), questions, expected, complete=True)


def unstructured(seed: int, *, sparse: bool) -> Case:
    """Ask three disjoint eight-member Collections without planting an answer."""
    rng = Random(seed)
    case = ordered(rng.getrandbits(60), count=0)
    if sparse:
        case.facts = case.facts[: len(case.facts) // 3]
    case.complete = False
    for _ in range(48):
        ids = rng.sample(range(96), 24)
        case.questions.append((_tree(ids[:8]), _tree(ids[8:16]), _tree(ids[16:])))
        # No externally supplied witness here. Require the entire sets to
        # agree and to be nonempty on this consistent record.
        case.reference.append(frozenset())
    return case
