"""Compare contextual judgments with the description of that particular article."""

from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.descriptions.lookup import DEST, Descriptions
from ai.training.descriptions.meaning.checks import context, sample, uses
from ai.training.descriptions.meaning.checks.comparisons import ROOT
from ai.training.descriptions.meaning.checks.report import Evaluation

if TYPE_CHECKING:
    from collections.abc import Iterator, Mapping, Sequence

    from ai.training.descriptions.meaning.checks.comparisons import Pair


class Answer(NamedTuple):
    """An author can use both expressions or neither."""

    mention: int
    entire: int


def matches(proposed: str, actual: str) -> Answer:
    """Count only complete adjacent words, keeping all punctuation in place."""
    line = " ".join(actual.casefold().split())
    return Answer(int(f" {proposed} " in f" {line} "), int(line == proposed))


def panels(t: context.Request) -> Iterator[str]:
    """Preserve the two samples even where they share questions."""
    for name, available in (("disputed", t.disputed), ("repeated", t.isolated)):
        if available:
            yield name
            if not t.shown:
                yield name + "_hidden"


def comparisons(a: uses.Verdict, b: uses.Verdict) -> Iterator[tuple[str, bool]]:
    """Orient a comparison using the reader verdicts only."""
    yield "elected", True
    for key, x, y in (
        ("applies", a.applies, b.applies),
        ("close", a.close, b.close),
        ("close_applies", a.close_applies, b.close_applies),
    ):
        if x != y:
            yield key, bool(x)


def evaluate(
    root: Path,
    selected: Sequence[context.Question],
    requests: Mapping[str, context.Request],
    judgments: Mapping[Pair, uses.Verdict],
    descriptions: Mapping[int, str],
) -> None:
    """Report textual mentions separately from opinions about defensibility."""
    totals: dict[tuple[str, str, str], Evaluation] = {}
    role_counts: Counter[tuple[str, str, int, int, int, int]] = Counter()
    eligible: Counter[tuple[str, int]] = Counter()
    for q in selected:
        t = q.test
        r = requests[t.code]
        actual = descriptions[r.row]
        allowed = 1 <= len(actual.split()) <= 64
        for panel in panels(r):
            eligible[(panel, int(allowed))] += 1
            if not allowed:
                continue
            p, z = judgments[t.first.key], judgments[t.second.key]
            a, b = matches(t.first.y, actual), matches(t.second.y, actual)
            for arm, role, answer in (("P", p, a), ("R", z, b)):
                role_counts[(panel, arm, role.close, role.applies, *answer)] += 1
            for label, forward in comparisons(p, z):
                for name, s, tally in zip(Answer._fields, a, b, strict=True):
                    key = panel, label, name
                    x, y = (s, tally) if forward else (tally, s)
                    totals[key] = totals.get(key, Evaluation()).add(1, x, y)
    folder = root / "context"
    sample.table(
        folder / "available.tsv",
        "set present articles",
        ((group, str(ok), str(n)) for (group, ok), n in sorted(eligible.items())),
    )
    sample.table(
        folder / "named.tsv",
        "set criterion outcome groups pairs marked unmarked gains losses ties",
        ((*k, *map(str, v)) for k, v in sorted(totals.items())),
    )
    sample.table(
        folder / "support.tsv",
        "set arm close applies mention entire articles",
        ((*map(str, k), str(n)) for k, n in sorted(role_counts.items())),
    )


def score(root: Path, replies: Path, locked: str, source: Path = DEST) -> None:
    """Check the locked ratings before and after looking up the reserved articles."""
    if sample.digest(replies) != locked:
        raise ValueError("Reader verdicts differ from the sealed list")
    rows = context.available(root)
    selected = [q for q in context.panel(root) if rows[q.test.code].row >= 0]
    judgments = uses.judge(root / "context", selected, replies)
    indices = sorted(rows[q.test.code].row for q in selected)
    if len(set(indices)) != len(indices) or any(i % 5 != 4 for i in indices):
        raise ValueError("Repeated article or wrong fold")
    with Descriptions("train", source) as descriptions:
        actual = {i: descriptions.text(i) for i in indices}
    if sample.digest(replies) != locked:
        raise ValueError("Verdicts changed")
    evaluate(root, selected, rows, judgments, actual)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--ratings", type=Path, required=True)
    parser.add_argument(
        "--locked", required=True, help="SHA-256 of the sealed contextual ratings"
    )
    args = parser.parse_args()
    score(args.root, args.ratings, args.locked)
