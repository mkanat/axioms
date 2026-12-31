"""Check how often a stock spelling, literal overlap or a strong column suffices."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.heading.openings import sample
from ai.training.heading.score import records
from ai.training.heading.validation import counts
from ai.training.heading.writer import LINE, Writer

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.heading.openings import Trial
    from ai.training.heading.predict import Proposals
    from ai.training.heading.writer import Vote

METHODS = ("stock", "ordinal", "prior", "lead", "rotate", "linked")


def diagnostics(w: Writer, t: Trial, g: Proposals, column: Vote) -> Iterator[str]:
    """Classify a real continuation by the training evidence and answer exposure."""
    h = t.outcome.line
    yield "all"
    rank = w.codes.get(h, 0) - 3
    if rank < 1:
        yield "absent"
    elif rank <= 10:
        yield "top10"
    elif rank <= 100:
        yield "11-100"
    else:
        yield "tail"
    if rank < 1 or rank > 100:
        yield "outside100"
    lead = {s.casefold() for s in t.prompt.lead}
    prior = w.heads[t.prompt.prior].casefold().split()
    if lead.union(prior).isdisjoint(h.casefold().split()):
        yield "disjoint"
        if not t.outcome.repeated_span and h[0].isalpha():
            yield "clean"
            if rank < 1 or rank > 100:
                yield "outside_clean"
    if g["linked"] != w.heads[column.code]:
        raise ValueError("Mismatched column")
    yield strength(column)


def strength(column: Vote) -> str:
    """Bin the highest training share separately from the no-cue fallback."""
    if not column.cue:
        return "fallback"
    if column.votes == column.openings:
        return "whole"
    if 2 * column.votes >= column.openings:
        return "half"
    if 4 * column.votes >= column.openings:
        return "quarter"
    return "weak"


def inspect(split: str) -> None:
    """Keep the raw next paragraph, the projected pair and End distinct."""
    w = Writer()
    groups = Counter((t.prompt.prior, t.prompt.depth) for t in sample(w, split))
    tables: dict[str, Counter[str]] = defaultdict(Counter)
    raw: Counter[str] = Counter()
    targets: Counter[str] = Counter()
    exact: Counter[str] = Counter()
    answers: Counter[str] = Counter()
    for t, g in records(w, split):
        first = t.outcome.immediate
        h = t.outcome.line
        column = w.direct(t.prompt).choose(LINE)
        raw["all"] += 1
        for m in METHODS:
            raw[m] += bool(first) and first == g[m]
        if not h:
            continue
        targets[h] += 1
        answers[g["linked"]] += 1
        if g["linked"] == h:
            exact[h] += 1
        fixed = groups[(t.prompt.prior, t.prompt.depth)] == 1
        labels = ["fixed" if fixed else "moved", *diagnostics(w, t, g, column)]
        for label in labels:
            tables[label]["n"] += 1
            tables[label]["known"] += h in w.codes
            for m in METHODS:
                tables[label][m] += g[m] == h
    print("raw", dict(raw))
    for label, counter in tables.items():
        print(label, dict(counter))
    for label, counter in (
        ("targets", targets),
        ("proposals", answers),
        ("exact", exact),
    ):
        print(label, len(counter), counter.most_common(12))
    train = counts()
    for name in sorted(train, key=lambda s: -train[s].documents)[:12]:
        print("most pages", name, train[name].documents, train[name].before_docs)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    inspect(parser.parse_args().split)
