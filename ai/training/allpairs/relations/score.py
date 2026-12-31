"""Check novel observations, crossed assignments and dictionary relation type."""

from __future__ import annotations

import sqlite3
from collections import Counter, defaultdict
from contextlib import closing
from hashlib import sha256
from itertools import combinations
from math import isclose
from typing import TYPE_CHECKING

from .discover import ROOT, RULES, WORK, Data, Transfer, half, triples

if TYPE_CHECKING:
    from .discover import Pair, Scores

INVERSE = {
    "synonyms": "synonyms",
    "antonyms": "antonyms",
    "coordinate_terms": "coordinate_terms",
    "hypernyms": "hyponyms",
    "hyponyms": "hypernyms",
}
KINDS = tuple(INVERSE)
type Labels = dict[Pair, str]


def order(pair: Pair) -> bytes:
    """Order frames reproducibly without regard to their counts."""
    return sha256(" ".join(pair).encode()).digest()


def compare(a: float, b: float) -> int:
    """Record an assignment as preferred, tied or dispreferred."""
    return 0 if isclose(a, b, rel_tol=1e-12) else (1 if a > b else -1)


def summarize(rows: list[list[int]], names: tuple[str, ...], reference: int) -> None:
    """Compare the outcomes on each trial with one common rule."""
    print("trials", len(rows), "rule win tie loss improved worse vs", names[reference])
    for i, name in enumerate(names):
        outcomes = Counter(r[i] for r in rows)
        print(
            name,
            outcomes[1],
            outcomes[0],
            outcomes[-1],
            sum(r[i] > r[reference] for r in rows),
            sum(r[i] < r[reference] for r in rows),
        )


def crossed(data: Data, pool: set[str], answers: dict[Pair, str]) -> None:
    """Supply two test middles and ask which one belongs to which frame."""
    models = [Transfer(data, pool, i) for i in (1, 0)]
    choices = {p: data.candidates(p, pool) for p in answers}
    ordered = sorted(answers, key=order)
    used: set[Pair] = set()
    rows: list[list[int]] = []
    for i, p in enumerate(ordered):
        if p in used:
            continue
        x = answers[p]
        for j in range(i + 1, len(ordered)):
            q = ordered[j]
            y = answers[q]
            if (
                q in used
                or y == x
                or y not in choices[p]
                or x not in choices[q]
                or not set(p).isdisjoint(q)
            ):
                continue
            left = models[half(p[0])]
            right = models[half(q[0])]
            scores = zip(
                left.scores(p, x),
                right.scores(q, y),
                left.scores(p, y),
                right.scores(q, x),
                strict=True,
            )
            rows.append([compare(a * b, c * d) for a, b, c, d in scores])
            used.update((p, q))
            break
    print("eligible single answers", len(answers))
    summarize(rows, RULES, 0)


def transfer(data: Data, pool: set[str]) -> None:
    """Check actual later utterances after predictions have been saved."""
    later: dict[Pair, set[str]] = defaultdict(set)
    with (ROOT / "tatoeba/test.txt").open() as rows:
        for row in rows:
            for a, x, b in triples(row.casefold().split()):
                if (a, b) in data.frames:
                    later[(a, b)].add(x)
    answers: dict[Pair, str] = {}
    panels: dict[str, Counter[str]] = defaultdict(Counter)
    with (WORK / "predictions").open() as predictions:
        for line in predictions:
            a, b, *guesses = line.split()
            p = a, b
            actual = later.get(p, set())
            novel = actual - data.frames[p]
            eligible = novel & data.candidates(p, pool) if novel else set()
            if len(eligible) == 1:
                answers[p] = next(iter(eligible))
            hits = [y in actual for y in guesses]
            for panel in ("all", "once" if data.counts[p] == 1 else "repeated"):
                counts = panels[panel]
                counts["attempts"] += 1
                counts["seen"] += bool(actual)
                counts["novel"] += bool(novel)
                counts["eligible"] += bool(eligible)
                for name, hit in zip(RULES, hits, strict=True):
                    counts[name] += hit
                    counts[name + "+"] += hit and not hits[0]
                    counts[name + "-"] += hits[0] and not hit
    for panel, counts in panels.items():
        print(panel, dict(counts))
    crossed(data, pool, answers)


def read_labels(data: Data) -> Labels:
    """Filter unmarked lexical evidence independently of frame predictions."""
    labels: dict[Pair, set[str]] = defaultdict(set)
    query = """SELECT e.head, r.target, r.kind FROM relations r
               JOIN entries e ON e.id=r.entry
               WHERE r.kind IN (?,?,?,?,?) AND e.source='' AND r.source=''"""
    path = ROOT / "entries/entries.sqlite"
    with closing(sqlite3.connect(f"file:{path}?mode=ro", uri=True)) as db:
        for head, target, kind in db.execute(query, KINDS):
            a, b = str(head).casefold(), str(target).casefold()
            if (a, b) in data.frames:
                labels[(a, b)].add(str(kind))
            if (b, a) in data.frames:
                labels[(b, a)].add(INVERSE[str(kind)])
    unique = {p: next(iter(k)) for p, k in labels.items() if len(k) == 1}
    print(
        "uncovered",
        len(data.frames) - len(labels),
        "ambiguous",
        len(labels) - len(unique),
        "unique",
        len(unique),
    )
    print("kinds", dict(sorted(Counter(unique.values()).items())))
    return unique


def matches(data: Data) -> int:
    """Count all cross-half frame edges, collapsing multiple shared middles."""
    postings: dict[str, int] = defaultdict(int)
    right = (p for p in data.frames if half(p[0]) == 1)
    for i, p in enumerate(right):
        bit = 1 << i
        for word in data.frames[p]:
            postings[word] |= bit
    total = 0
    for p, cells in data.frames.items():
        if half(p[0]) == 0:
            union = 0
            for word in cells:
                union |= postings.get(word, 0)
            total += union.bit_count()
    return total


def census(data: Data, labels: Labels) -> None:
    """Count all cross-half similarities checkable on both ends."""
    halves = [[p for p in labels if half(p[0]) == i] for i in (0, 1)]
    totals: dict[str, Counter[Pair]] = defaultdict(Counter)
    for p in halves[0]:
        for q in halves[1]:
            kinds = (labels[p], labels[q])
            totals["all"][kinds] += 1
            once = data.counts[p] == data.counts[q] == 1
            if once:
                totals["once"][kinds] += 1
            if not data.frames[p].isdisjoint(data.frames[q]):
                totals["match"][kinds] += 1
                if once:
                    totals["match_once"][kinds] += 1
            if not data.frames[p].isdisjoint(data.frames.get(q[::-1], ())):
                totals["reverse"][kinds] += 1
    print("same kind / checkable by first kind", KINDS)
    for name, counts in sorted(totals.items()):
        expected = (
            sum(
                sum(counts[(k, j)] for j in KINDS) * sum(counts[(j, k)] for j in KINDS)
                for k in KINDS
            )
            / counts.total()
        )
        print(
            name,
            sum(counts[(k, k)] for k in KINDS),
            counts.total(),
            "permuted",
            round(expected, 2),
            *(f"{counts[(k, k)]}/{sum(counts[(k, j)] for j in KINDS)}" for k in KINDS),
        )


def jaccard(a: set[str], b: set[str]) -> float:
    """Compute shared positions divided by the size of their union."""
    n = len(a & b)
    return n / max(1, len(a) + len(b) - n)


def agreement(data: Data, p: Pair, q: Pair) -> Scores:
    """Compare frame profiles while preserving endpoint roles."""
    return (
        jaccard(data.frames[p], data.frames[q]),
        jaccard(set(data.after[p[0]]), set(data.after[q[0]]))
        + jaccard(set(data.before[p[1]]), set(data.before[q[1]])),
        jaccard(data.frames[p], data.frames.get(q[::-1], set())),
        min(data.counts[p], data.counts[q]) / max(data.counts[p], data.counts[q]),
    )


def assignments(data: Data, labels: Labels) -> None:
    """Cross two independent relation types, keeping eight endpoints distinct."""
    groups: dict[tuple[int, str], list[Pair]] = defaultdict(list)
    for p in sorted(labels, key=order):
        groups[(half(p[0]), labels[p])].append(p)
    rows: list[list[int]] = []
    for k, j in combinations(KINDS, 2):
        subset: list[list[int]] = []
        for a, b, c, d in zip(
            groups[(0, k)], groups[(0, j)], groups[(1, k)], groups[(1, j)], strict=False
        ):
            if len(set(a + b + c + d)) != 8:
                continue
            values = zip(
                agreement(data, a, c),
                agreement(data, b, d),
                agreement(data, a, d),
                agreement(data, b, c),
                strict=True,
            )
            subset.append([compare(s + t, u + v) for s, t, u, v in values])
        print(k, j)
        summarize(subset, ("joint", "marginal", "reverse", "count"), 0)
        rows.extend(subset)
    print("pooled")
    summarize(rows, ("joint", "marginal", "reverse", "count"), 0)


def main() -> None:
    """Evaluate saved training proposals on two external sources."""
    data = Data()
    pool = data.load()
    print("automatic matches", matches(data))
    transfer(data, pool)
    labels = read_labels(data)
    census(data, labels)
    assignments(data, labels)


if __name__ == "__main__":
    main()
