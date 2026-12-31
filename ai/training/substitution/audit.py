"""Check novelty, distinguish co-use, and score the frozen blind judgments."""

from __future__ import annotations

from collections import Counter, defaultdict
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.substitution.run import Rewrite


def inspect_training(
    cases: list[Rewrite], counts: Counter[str], rows: Iterator[list[str]]
) -> tuple[dict[Rewrite, float], set[tuple[Rewrite, str]]]:
    """Measure both reassembly of whole rows and direct positions at distance two."""
    pairs: dict[Rewrite, tuple[str, str]] = {}
    neighbors: dict[str, set[str]] = defaultdict(set)
    # Check complete token sequences at all occurrences of their rarest token.
    complete: set[tuple[str, ...]] = set()
    outer: dict[tuple[str, ...], set[tuple[Rewrite, str]]] = defaultdict(set)
    for case in cases:
        q = case.query
        x, y = q.source(), case.joint
        if counts[x] > counts[y]:
            x, y = y, x
        neighbors[x].add(y)
        pairs[case] = (x, y)
        for substitute in {case.local, case.signed, case.joint}:
            sentence = list(q.words)
            sentence[q.index] = substitute
            # Also check the same slot with one additional visible neighbor.
            for start in (q.index - 2, q.index - 1):
                if 0 <= start <= len(sentence) - 4:
                    outer[tuple(sentence[start : start + 4])].add((case, substitute))
            complete.add(tuple(sentence))
    queries: dict[str, list[tuple[int, list[str]]]] = defaultdict(list)
    for span in complete | set(outer):
        rare = min(span, key=counts.__getitem__)
        queries[rare].append((span.index(rare), list(span)))

    together, seen = _scan(rows, queries, neighbors)
    print(len(seen & complete), "distinct complete rewrites in training paragraphs")
    supported = {pair for span in seen & outer.keys() for pair in outer[span]}
    return {
        case: together[(x, y)] / counts[x] for case, (x, y) in pairs.items()
    }, supported


def _scan(
    rows: Iterator[list[str]],
    queries: dict[str, list[tuple[int, list[str]]]],
    neighbors: dict[str, set[str]],
) -> tuple[Counter[tuple[str, str]], set[tuple[str, ...]]]:
    together: Counter[tuple[str, str]] = Counter()
    seen: set[tuple[str, ...]] = set()
    for row in rows:
        for i, word in enumerate(row):
            if word in queries:
                for j, sentence in queries[word]:
                    if i >= j and row[i - j : i - j + len(sentence)] == sentence:
                        seen.add(tuple(sentence))
            if word in neighbors:
                nearby = set(row[i + 2 : i + 3])
                if i >= 2:
                    nearby.add(row[i - 2])
                for other in nearby & neighbors[word]:
                    together[(word, other)] += 1
    return together, seen


def read_ratings(filename: str, expected: set[str]) -> dict[str, str]:
    """Refuse to score the wrong panel or count missing labels as failures."""
    ratings: dict[str, str] = {}
    for row in (
        Path(__file__).with_name(filename).read_text(encoding="utf-8").splitlines()
    ):
        uid, first, second = row.split()
        if uid in ratings or first not in set("ecsg") or second not in set("ecsg"):
            raise ValueError(row)
        ratings[uid] = first + second
    if set(ratings) != expected:
        raise ValueError("Judged rewrites differ from generated rewrites")
    print(
        sum(a == b for a, b in ratings.values()),
        "full label agreements out of",
        len(ratings),
    )
    return ratings


def credit(votes: list[str]) -> list[int]:
    """Count grammaticality, coherence and gist credited by both readers."""
    return [sum(set(v) <= set(level) for v in votes) for level in ("ecs", "ec", "e")]


def score(
    groups: dict[str, list[Rewrite]],
    identifiers: dict[Rewrite, tuple[str, str, str]],
    extended: set[str],
) -> None:
    """Require exact label coverage and report both individual and joint support."""
    ratings = read_ratings(
        "ratings.tsv", {uid for triple in identifiers.values() for uid in triple}
    )
    print("group method n ties grammar coherent gist judge1-gist judge2-gist")
    for group, cases in groups.items():
        for i, method in enumerate(("local", "signed", "joint")):
            votes = [ratings[identifiers[c][i]] for c in cases]
            both = credit(votes)
            single = [sum(v[j] == "e" for v in votes) for j in (0, 1)]
            print(
                group, method, len(votes), sum(c.tied[i] for c in cases), *both, *single
            )
    agreed = [r for r in groups["lower"] + groups["higher"] if not r.tied[0]]
    print(len(agreed), "nominations with a unique local choice")
    for i in (0, 2):
        print(
            "local" if i == 0 else "joint",
            *credit([ratings[identifiers[r][i]] for r in agreed]),
        )
    for label, selected in (
        ("extended", extended),
        ("no extension", set(ratings) - extended),
    ):
        print(label, len(selected), *credit([ratings[uid] for uid in selected]))
