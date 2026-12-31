"""Evaluate replies after construction, with separate denominators for hard cases."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

from ai.training.revisions.meaning.evidence import Arc, Pathway
from ai.training.revisions.meaning.labels import repeated
from ai.training.revisions.meaning.lookup import Lookup
from ai.training.revisions.meaning.positions import (
    DISTINCT,
    MANY,
    PAIRS,
    SOLE_CHANGE,
    UNEQUAL,
    windows,
)
from ai.training.revisions.meaning.requests import paths

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.revisions.meaning.evidence import Links
    from ai.training.revisions.meaning.positions import Window

type Totals = dict[tuple[str, str], Tally]
INDIRECT = {
    "bridge",
    "chain",
    "strength",
    "prevalent",
    "joint",
    "union_cells",
    "swapped",
}


class Case(NamedTuple):
    """One known target after all forecasts, with its exposure class."""

    row: Window
    same: int
    adjacent: int
    direct: int
    via: int
    link: Links | None
    replies: dict[str, str]


def cases(source: Path, lookup: Lookup) -> Iterator[Case]:
    """Require a prediction record for every covered and uncovered target."""
    changes = (r for r in windows(source) if r.flags)
    with (source / "answers").open(encoding="ascii") as f:
        labels = next(f).split()[5:]
        for r, line in zip(changes, f, strict=True):
            i, same, adjacent, direct, via, *answers = map(int, line.split())
            if i != lookup.ids.get(r.x.casefold(), 0):
                raise ValueError("Question number changed")
            choices = {
                name: lookup.names[y] for name, y in zip(labels, answers, strict=True)
            }
            yield Case(r, same, adjacent, direct, via, lookup.get(r.x, r.y), choices)


class Context:
    """Controls unavailable to the writer."""

    def __init__(self, split: str) -> None:
        """Use dates only to estimate the scope for extraction artifacts."""
        if split == "pilot":
            split = "dev"
        self.excluded = repeated(split)
        self.dates: dict[int, tuple[int, str]] = {}
        with (PAIRS / f"{split}.dates.tsv").open(encoding="ascii") as f:
            for line in f:
                key, revision, date = line.split()
                self.dates[int(key)] = (int(revision), date)
        self.pages: set[int] = set()
        self.first: set[str] = set()
        self.pairs: set[tuple[str, str]] = set()

    def groups(self, c: Case) -> Iterator[str]:
        """Keep independent firsts and disjoint diagnostic conditions."""
        row = c.row
        yield "all"
        if row.page not in self.pages:
            self.pages.add(row.page)
            yield "first_page"
        x, y = row.x.casefold(), row.y.casefold()
        if x not in self.first:
            self.first.add(x)
            yield "first_source"
        if (x, y) not in self.pairs:
            self.pairs.add((x, y))
            yield "first_exchange"
        yield from self.screen(row)
        if self.clear(row) and not c.adjacent:
            yield "later_clear_fresh"
            if row.flags & DISTINCT:
                yield "later_clear_fresh_strict"
                if c.direct > 1:
                    yield "later_clear_fresh_strict_competing"

        yield from exposure(c)

    def clear(self, row: Window) -> bool:
        """Test recency and absence from whole-paragraph repetitions jointly."""
        return self.dates[row.page][1] >= "2024-01-01" and row.new not in self.excluded

    def screen(self, row: Window) -> Iterator[str]:
        """Distinguish extraction exposure, Mass overlap and changing width."""
        rev, date = self.dates[row.page]
        if rev != row.revision:
            raise ValueError("Mismatched page revision")
        if date < "2023-10-01":
            yield "early"
        if date >= "2024-01-01":
            yield "later"
            if row.new not in self.excluded:
                yield "later_clear"
        flags = row.flags
        if flags & DISTINCT:
            yield "strict"
        if flags & SOLE_CHANGE:
            yield "sole"
        if row.before != row.after:
            yield "shifted"
        if flags & MANY:
            yield "collection"
            if flags & UNEQUAL:
                yield "unequal"
            if flags & DISTINCT:
                yield "strict_collection"


def exposure(c: Case) -> Iterator[str]:
    """Distinguish never observed exchanges from novel exterior positions."""
    if c.direct:
        yield "known_source"
    if c.direct > 1:
        yield "competing"
    if c.same == 0:
        yield "new_frame"
    if c.adjacent == 0:
        yield "new_neighbors"
        if c.row.flags & DISTINCT:
            yield "strict_new_neighbors"
    yield from route(c)


def route(c: Case) -> Iterator[str]:
    """Distinguish direct links, indirect paths and absent evidence."""
    if isinstance(c.link, Arc):
        yield "direct"
        if c.link.forward:
            yield "forward_seen"
        else:
            yield "only_reversed"
        if c.link.forward and c.link.backward and c.link.pages >= 2:
            yield "both_orders"
    else:
        yield "unseen"
        if c.via:
            yield "unseen_with_options"
        if isinstance(c.link, Pathway):
            yield "path"
            if c.row.flags & DISTINCT:
                yield "strict_path"


@dataclass(slots=True)
class Tally:
    """Every answer compared to a fixed control at exactly the same requests."""

    n: int = 0
    issued: int = 0
    first: int = 0
    width: int = 0
    exact: int = 0
    changed: int = 0
    gains: int = 0
    losses: int = 0
    pages: Counter[int] = field(default_factory=Counter)
    words: Counter[str] = field(default_factory=Counter)

    def add(self, row: Window, candidate: str, baseline: str) -> None:
        """Partial credit is reported separately and never used to select a writer."""
        self.n += 1
        actual = row.y.casefold()
        if candidate:
            self.issued += 1
            self.first += candidate.partition(" ")[0] == actual.partition(" ")[0]
            self.width += candidate.count(" ") == actual.count(" ")
            self.exact += candidate == actual
        if candidate != baseline:
            self.changed += 1
            self.gains += candidate == actual
            self.losses += baseline == actual
        delta = int(candidate == actual) - int(baseline == actual)
        self.pages[row.page] += delta
        self.words[row.x.casefold()] += delta

    def summary(self) -> tuple[int, ...]:
        """Count better and worse pages and sensitivity to the most helpful words."""
        net = self.gains - self.losses
        drop = net - sum(max(n, 0) for _, n in self.words.most_common(10))
        return (
            self.n,
            len(self.pages),
            len(self.words),
            self.issued,
            self.first,
            self.width,
            self.exact,
            self.changed,
            self.gains,
            self.losses,
            sum(i > 0 for i in self.pages.values()),
            sum(i < 0 for i in self.pages.values()),
            drop,
            sum(i > 0 for i in self.words.values()),
            sum(i < 0 for i in self.words.values()),
            max(self.words.values()),
            min(self.words.values()),
        )


def control(name: str) -> str:
    """Use the same vocabulary and claims for the corresponding baseline."""
    if name in {"bridge_first", "joint_first", "swapped_first"}:
        return "bridge_first"
    if name in INDIRECT:
        return "bridge"
    if name in {"common", "ranked", "near", "all_plain", "wrong", "all_columns"}:
        return "common"
    if name in {"forward_first", "aligned_first"}:
        return "forward_first"
    return {"together": "both", "retry": "aligned"}.get(name, "forward")


def report(split: str) -> str:
    """Save denominators, exposure and paired changes together."""
    source, training = paths(split)
    stats: Totals = defaultdict(Tally)
    context = Context(split)
    rows = cases(source, Lookup(training))
    for c in rows:
        for group in context.groups(c):
            for k, claim in c.replies.items():
                stats[(group, k)].add(c.row, claim, c.replies[control(k)])
    out = [
        (
            "group method baseline n pages words issued first width exact changed gains losses "
            "pages_up pages_down net_without_best_ten words_up words_down best_word_net worst_word_net"
        )
    ]
    for (group, k), row in sorted(stats.items()):
        values = " ".join(map(str, row.summary()))
        out.append(f"{group} {k} {control(k)} {values}")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("pilot", "test", "dev"))
    a = parser.parse_args()
    source, _ = paths(a.split)
    (source / "writing.txt").write_text(report(a.split), encoding="ascii")
