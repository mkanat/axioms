"""Score paired judgments of the use of a specific expression in fresh articles."""

from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.meaning.checks import context, ratings, sample
from ai.training.descriptions.meaning.checks.comparisons import ROOT, edges
from ai.training.descriptions.meaning.checks.report import Evaluation

if TYPE_CHECKING:
    from collections.abc import Iterator, Mapping, Sequence

    from ai.training.descriptions.meaning.checks.comparisons import Pair

ALLOWED = frozenset(a + b for a in ratings.CODES for b in "ARFU")


class Verdict(NamedTuple):
    """Keep semantic judgments independent of suitability as a description."""

    close: int
    same: int
    applies: int
    close_applies: int
    role: int
    false: int
    unsure_relation: int
    unsure_support: int
    a_close: int
    b_close: int


def both(a: str, b: str) -> Verdict:
    """Score the two responses only after checking all fields."""
    if a not in ALLOWED or b not in ALLOWED:
        raise ValueError(f"Unknown code {(a, b)}")
    m = ratings.both(a[0], b[0])
    good = int(a[1] == b[1] == "A")
    return Verdict(
        m.close,
        m.same,
        good,
        m.close * good,
        int(a[1] == b[1] == "R"),
        int(a[1] == b[1] == "F"),
        m.unsure,
        int("U" in {a[1], b[1]}),
        m.a_close,
        m.b_close,
    )


def judge(
    folder: Path,
    questions: Sequence[context.Question],
    path: Path,
) -> dict[Pair, Verdict]:
    """Join responses by their IDs. Preserve the response matrix for audit."""
    cards = list(context.items(q.test for q in questions))
    labels = ratings.read(cards, path, ALLOWED)
    values = {}
    counts: Counter[tuple[str, str, str]] = Counter()
    for q in cards:
        a, b = (labels[(r, q.tag)] for r in sample.ROLES)
        if q.key in values:
            raise ValueError("Repeated display")
        values[q.key] = both(a, b)
        counts[(q.side, a, b)] += 1
    sample.table(
        folder / "agreements.tsv",
        "arm a b n",
        ((*k, str(n)) for k, n in sorted(counts.items())),
    )
    return values


def panels(t: context.Request) -> Iterator[str]:
    """Apply the exposure and evidence checks after issuing questions."""
    if t.disputed:
        yield "disputed"
        if t.eligible:
            yield "disputed_minimum"
        if t.reciprocal:
            yield "disputed_reciprocal"
        if not t.shown:
            yield "disputed_hidden"
    if t.isolated:
        yield "repeated"
        if not t.shown:
            yield "repeated_hidden"


def aggregate(
    questions: Sequence[context.Question],
    requests: Mapping[str, context.Request],
    results: Mapping[Pair, Verdict],
) -> Iterator[tuple[str, ...]]:
    """Pair all judgments on the same expression in the same paragraph."""
    totals: dict[tuple[str, int, str], Evaluation] = {}
    for q in questions:
        c = q.test
        x, y = results[c.first.key], results[c.second.key]
        for name in panels(requests[c.code]):
            for step in (0, c.first.step):
                for key, a, b in zip(Verdict._fields, x, y, strict=True):
                    k = name, step, key
                    totals[k] = totals.get(k, Evaluation()).add(1, a, b)
    for (name, step, field), out in sorted(totals.items()):
        yield name, str(step), field, *map(str, out)


def shift(
    questions: Sequence[context.Question],
    lexical: Mapping[Pair, ratings.Judgment],
    results: Mapping[Pair, Verdict],
) -> Iterator[tuple[str, ...]]:
    """Read the same expressions in isolation and with the marked use visible."""
    counts: Counter[tuple[str, int, int, int, int, int]] = Counter()
    for q in questions:
        if not q.isolated:
            continue
        for side, e in zip(("P", "R"), q.test[1:], strict=True):
            earlier, later = lexical[e.key], results[e.key]
            counts[
                (
                    side,
                    earlier.close,
                    later.close,
                    earlier.same,
                    later.same,
                    later.applies,
                )
            ] += 1
    for key, n in sorted(counts.items()):
        yield *map(str, key), str(n)


def score(root: Path, context_ratings: Path, bare_ratings: Path) -> None:
    """Compare independently coded isolated pairs and actual paragraph readings."""
    folder = root / "context"
    status = context.available(root)
    selected = context.panel(root)
    if set(status) != {q.test.code for q in selected}:
        raise ValueError("Questions changed after nomination")
    accepted = [q for q in selected if status[q.test.code].row >= 0]
    inventory = {e.key: e for e in edges(root / "proposals.tsv")}
    lexical = ratings.judge(root, bare_ratings, list(sample.rows(root, inventory)))
    results = judge(folder, accepted, context_ratings)
    header = " ".join(("test", "pass", "judgment", *Evaluation._fields))
    sample.table(folder / "scores.tsv", header, aggregate(accepted, status, results))
    sample.table(
        folder / "shift.tsv",
        "arm bare contextual same_bare same_contextual applies n",
        shift(accepted, lexical, results),
    )
    codes = Counter(
        (q.disputed, q.isolated, q.eligible, q.reciprocal, q.row >= 0, q.shown)
        for q in status.values()
    )
    sample.table(
        folder / "offers.tsv",
        "disputed repeated eligible reciprocal available shown requests",
        ((*map(str, map(int, k)), str(n)) for k, n in sorted(codes.items())),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--merge", action="store_true")
    parser.add_argument("--ratings", type=Path)
    parser.add_argument("--bare", type=Path)
    args = parser.parse_args()
    if args.merge:
        ratings.merge(
            args.root / "context", args.root / "context" / "ratings.tsv", ALLOWED
        )
    else:
        if not args.ratings or not args.bare:
            parser.error("Provide both rating files")
        score(args.root, args.ratings, args.bare)
