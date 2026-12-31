"""Check whether a six absent from training occurred in the visible opening."""

from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass, field
from itertools import pairwise
from typing import TYPE_CHECKING

from ai.training.prose.returns.checks.grouping import SIZE, ledger
from ai.training.prose.returns.checks.measure import Corpus, labels
from ai.training.prose.returns.checks.preflight import BASES, mapped
from ai.training.prose.returns.checks.witnesses.confirm import (
    EVIDENCE,
    GROUPS,
    ORDERS,
    Choice,
    Numbers,
    target,
)
from ai.training.prose.returns.checks.witnesses.evaluate import RULES, permissions

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.prose.returns.checks.direct import Words
    from ai.training.prose.returns.checks.measure import Reference


METHODS = (*labels((0,) * 60), *(n for n in RULES if not n.endswith("_first")))
CONTRASTS = (
    *(("literal", k) for k in METHODS if k != "literal"),
    ("position", "mass"),
    ("mass", "written"),
    ("position", "written"),
    ("position_both", "mass_both"),
    ("mass_both", "written_both"),
    ("position_both", "written_both"),
    ("written_both", "written_named_both"),
)
SCOPES = ("new", "prompt_contains", "prompt_new", "clear_prompt_new", "article_new")


def previous(words: Words, earlier: set[Words]) -> Iterator[int]:
    """Release a prior six into the opening only when its last word has been seen."""
    spans = [words[k : k + 6] for k in range(len(words) - 5)]
    supplied: set[Words] = set()
    for cut in range(1, len(spans)):
        if cut >= 6:
            supplied.add(spans[cut - 6])
        offered = spans[cut]
        yield 1 + 2 * int(offered in supplied) + 4 * int(offered in earlier)
    earlier.update(spans)


def scopes(bits: int) -> Iterator[str]:
    """Keep the paragraph and article exposure conditions separate."""
    if not bits:
        return
    yield "new"
    if bits & 2:
        yield "prompt_contains"
    else:
        yield "prompt_new"
        if bits & 8:
            yield "clear_prompt_new"
        if not bits & 4:
            yield "article_new"


def openings(c: Corpus) -> tuple[bytearray, Counter[str]]:
    """Locate every author six absent from training, including the non-switches."""
    flags = bytearray(len(c.seen))
    history: set[Words] = set()
    for row, (a, b) in enumerate(pairwise(c.start)):
        if row and c.pages[row] != c.pages[row - 1]:
            history.clear()
        words = tuple(c.words[a : b - 1])
        clear = not any(c.rows[2 * row : 2 * row + 2])
        for i, bits in enumerate(previous(words, history), a - row - 2):
            if not c.seen[i]:
                flags[i] = bits + 8 * int(clear)
    totals: Counter[str] = Counter()
    for value, count in Counter(flags).items():
        for group in scopes(value):
            totals[group] += count
    return flags, totals


def recovered(panel: Words, counts: Words, truth: Words) -> set[str]:
    """Record exact recoveries within the training-absent cases only."""
    hits = {key for key, reply in labels(panel).items() if reply == truth}
    if "literal" in hits:
        raise ValueError("A literal continuation cannot be absent from training")
    if not counts:
        return hits
    for j, g in enumerate(GROUPS):
        k = 9 * (j + 1)
        c = Choice(panel[k], panel[k + 1], panel[k + 2], panel[k + 3 : k + 9])
        if c.actual != truth:
            continue
        n = Numbers._make(counts[8 * j : 8 * j + 8])
        allowed = permissions(g, c, n)
        if allowed[g + "_first"] != (g in hits):
            raise ValueError(("Switch mismatch", g, c))
        hits.update(name for name, accept in allowed.items() if accept)
    return hits


@dataclass
class Changes:
    """Tally directions, distinct strings and the first occurrence of each outcome."""

    changes: list[int] = field(default_factory=lambda: [0, 0])
    distinct: tuple[set[Words], set[Words]] = field(
        default_factory=lambda: (set(), set())
    )
    first: list[int] = field(default_factory=lambda: [-1, -1])
    page: Counter[int] = field(default_factory=Counter)

    def observe(self, i: int, r: Reference, *, loss: bool) -> None:
        """Accumulate one exact gain or loss."""
        self.changes[loss] += 1
        self.distinct[loss].add(r.truth)
        self.page[r.page] += -1 if loss else 1
        if self.first[loss] < 0:
            self.first[loss] = i

    def totals(self) -> Words:
        """Count positive and negative articles separately."""
        return (
            *self.changes,
            *map(len, self.distinct),
            sum(x > 0 for x in self.page.values()),
            sum(x < 0 for x in self.page.values()),
            *self.first,
        )


class Tables:
    """Measure changes over the same newly classified openings."""

    def __init__(self) -> None:
        """Initialize paired records even when there are no exact hits."""
        self.records = {(s, a, b): Changes() for s in SCOPES for a, b in CONTRASTS}

    def add(self, i: int, r: Reference, flags: int, hits: set[str]) -> None:
        """Skip jointly incorrect or jointly successful methods."""
        if not hits:
            return
        for a, b in CONTRASTS:
            if (a in hits) != (b in hits):
                for s in scopes(flags):
                    self.records[(s, a, b)].observe(i, r, loss=a in hits)

    def show(self, data: str, split: str, voice: str, n: Counter[str]) -> None:
        """Report denominators for every exposure condition."""
        for (s, a, b), counts in self.records.items():
            print(data, split, voice, s, n[s], a, b, *counts.totals(), sep="\t")


def run(data: str, split: str) -> None:
    """Apply a post-writing exposure audit without revising a single answer."""
    c = Corpus(BASES[data], split)
    flags, totals = openings(c)
    entries = EVIDENCE.iter_unpack(mapped(target(data, split, "counts")))
    current = next(entries, None)
    tables = [Tables(), Tables()]
    for row in SIZE.iter_unpack(mapped(ledger(data, split))):
        i: int = row[0]
        named: Words = ()
        if current is not None and current[0] == i:
            named = current[1:]
            current = next(entries, None)
        if not flags[i]:
            continue
        r = c.ref(i)
        tables[0].add(i, r, flags[i], recovered(row[1:61], named[:24], r.truth))
        tables[1].add(i, r, flags[i], recovered(row[61:], named[24:], r.truth))
    if current is not None:
        raise ValueError("Unused support counts")
    print(
        *[
            "data",
            "split",
            "voice",
            "scope",
            "opportunities",
            "before",
            "after",
            "gained",
            "lost",
            "distinct_gained",
            "distinct_lost",
            "pages_up",
            "pages_down",
            "first_gain",
            "first_loss",
        ],
        sep="\t",
    )
    for voice, table in zip(ORDERS, tables, strict=True):
        table.show(data, split, voice, totals)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", choices=BASES)
    parser.add_argument("--split", choices=["dev", "test"], default="dev")
    args = parser.parse_args()
    if args.data != "full" and args.split == "test":
        parser.error("The pilot and introductions use development only")
    run(args.data, args.split)
