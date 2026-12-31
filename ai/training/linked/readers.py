"""Blind reading of whether a linked alternative really preserves the assertion."""

from __future__ import annotations

import argparse
import hashlib
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.corpus.prepare import number
from ai.training.linked.audit import load
from ai.training.linked.questions import OUT, read, utterances

if TYPE_CHECKING:
    from ai.training.linked.questions import Table

RATINGS = Path(__file__).with_name("ratings.tsv")


def displays(rows: Table) -> dict[str, tuple[str, int, int, str]]:
    """Take a fixed sample without inspecting any answers or scores."""
    seen: set[int] = set()
    items: dict[str, tuple[str, int, int, str]] = {}
    trials = read("test", 0)
    ordered = sorted(enumerate(trials), key=lambda p: number("sample " + p[1].record()))
    for name, limit in (
        ("clean-direct", 50),
        ("clean-indirect", 100),
        ("direct", 25),
        ("indirect", 25),
    ):
        remaining = limit
        for i, t in ordered:
            if t.panel != name or not seen.isdisjoint(t.groups(rows)):
                continue
            a, b, c = t.prompts + t.answers
            flip = number("order " + t.record()) % 2
            display = "\t".join(
                " ".join(rows[u].words) for u in ((a, c, b) if flip else (a, b, c))
            )
            key = hashlib.sha256(display.encode()).hexdigest()[:12]
            if key in items:
                raise ValueError("Repeated blind display")
            items[key] = name, i, flip + 1, display
            seen.update(t.groups(rows))
            remaining -= 1
            if not remaining:
                break
    return items


def score(items: dict[str, tuple[str, int, int, str]]) -> None:
    """Count independent agreement, including ambiguous or incorrect links."""
    ratings = {
        k: (int(x), int(y))
        for k, x, y in (
            line.split() for line in RATINGS.read_text(encoding="utf-8").splitlines()
        )
    }
    if ratings.keys() != items.keys():
        raise ValueError("A display or its review changed")
    outcomes: dict[str, Counter[str]] = defaultdict(Counter)
    recovered: dict[str, Fraction] = defaultdict(Fraction)
    scores = load("test", 0)
    for key, (name, i, position, _) in items.items():
        x, y = ratings[key]
        stats = outcomes[name]
        stats["N"] += 1
        if x == y:
            stats["agreement"] += 1
            if x == position:
                stats["linked_only"] += 1
                recovered[name] += scores[i]["pieces"]
            elif x == 0:
                stats["neither"] += 1
            elif x == 3:
                stats["both"] += 1
            else:
                stats["other_only"] += 1
        stats["both_include_link"] += (x & y & position) == position
    for k, counts in outcomes.items():
        print(k, dict(counts), "pieces_on_linked_only", recovered[k])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--score", action="store_true")
    args = parser.parse_args()
    records = displays(utterances("test"))
    if args.score:
        score(records)
    else:
        path = OUT / "review.tsv"
        path.write_text(
            "".join(f"{k}\t{records[k][-1]}\n" for k in sorted(records)),
            encoding="utf-8",
        )
        print(path, len(records))
