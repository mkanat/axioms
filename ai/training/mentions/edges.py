"""Check sealed two-sided boundary choices against unrevealed editorial links."""

from __future__ import annotations

import argparse
import hashlib
import mmap
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Literal, NamedTuple

from ai.training.corpus.links.lookup import References
from ai.training.mentions.prepare import OUT, PROSE, WIDTH

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.corpus.links.lookup import Link


METHODS = (
    "Single",
    "Capital",
    "Longest",
    "Letters",
    "Pages",
    "Varied",
    "Pairs",
    "Half",
    "Quarter",
    "Tenth",
    "Move",
    "Join",
    "Begin",
    "End",
    "Lead",
    "Across",
    "Mixed",
    "Raw",
    "Rotate",
    "RotatedPrefix",
    "Shared",
    "Glue",
    "Internal",
    "Inside",
    "Fuse",
    "Guide",
    "RawCase",
    "SharedCase",
    "LeadCase",
)
CONTRASTS = (
    ("SharedCase", "RawCase"),
    ("SharedCase", "LeadCase"),
    ("Lead", "Rotate"),
    ("Shared", "Raw"),
    ("Move", "Quarter"),
    ("Join", "Pairs"),
    ("Inside", "Glue"),
)
type Group = tuple[int, int]


def table(path: Path, kind: Literal["I", "B"] = "I") -> memoryview[int]:
    """Map an array without copying it."""
    with path.open("rb") as f:
        return memoryview(mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)).cast(kind)


class Label(NamedTuple):
    """Raw offsets in the sample include a single End token in every row."""

    key: int
    page: int
    row: int
    start: int
    stop: int
    anchor: int
    source: tuple[str, ...]
    repeated: bool

    @property
    def actual(self) -> Group:
        """Read distances in the supplied link."""
        return self.anchor - self.start, self.stop - self.anchor - 1

    @property
    def phrase(self) -> tuple[str, ...]:
        """Read the reference Masses for reporting only."""
        return self.source[self.start : self.stop]


def priority(row: int, i: int) -> bytes:
    """Assign a rank independently of the spelling and predictions."""
    return hashlib.sha256(f"interior/{row}/{i}".encode()).digest()


def choose(row: int, s: Link, words: tuple[str, ...]) -> int | None:
    """Take a single alphabetic anchor per link after every decision is stored."""
    options = (i for i in range(s.start, s.stop) if words[i].isalpha())
    return min(options, key=lambda i: priority(row, i), default=None)


class Observed:
    """Direct positions around the indicated anchor and the sealed predictions."""

    def __init__(self, out: Path) -> None:
        """Open the sampled position matrices."""
        self.ids = table(out / "table")
        self.cells = table(out / "cells")
        self.guesses = table(out / "answers", "B")
        self.text = table(out / "text")
        if len(self.guesses) != len(self.text) * len(METHODS):
            raise ValueError("Incomplete responses")

    def count(self, pos: int, w: int) -> int:
        """Look up an exact w-token Collection ending at pos."""
        if not 1 <= w <= WIDTH + 1:
            raise ValueError("Length outside the table")
        return self.cells[9 * self.ids[(WIDTH + 1) * pos + w - 1]]

    def reused(self, q: Label) -> bool:
        """Check every training-contiguous nine-token interval covering the anchor."""
        n = min(WIDTH + 1, len(q.source))
        return any(
            self.count(q.key + i, n)
            for i in range(max(n - 1, q.anchor), min(len(q.source), q.anchor + n))
        )

    def classify(self, q: Label) -> str:
        """Keep unobserved words and unobserved multiword spellings apart."""
        w = q.stop - q.start
        if w > WIDTH:
            return "long"
        if self.count(q.key + q.stop - 1, w):
            return "known"
        if any(not self.count(q.key + i, 1) for i in range(q.start, q.stop)):
            return "new_mass"
        return "new_combination"

    def guesses_at(self, at: int) -> tuple[Group, ...]:
        """Read left and right distances from the original hidden decisions."""
        a = at * len(METHODS)
        return tuple(divmod(i, WIDTH) for i in self.guesses[a : a + len(METHODS)])


def omitted(split: str) -> set[int]:
    """Exclude retained whole-paragraph matches in either training set or prior dev."""
    with (PROSE / f"{split}.repeats.tsv").open(encoding="utf-8") as f:
        return {int(line.split("\t", 1)[0]) for line in f}


def rows(split: str) -> Iterator[tuple[int, int, tuple[str, ...]]]:
    """Recover original row numbers and sample positions."""
    pos = 0
    with (OUT / split / "rows").open(encoding="utf-8") as f:
        for line in f:
            index, text = line.split("\t", 1)
            words = tuple(text.split())
            yield pos, int(index), words
            pos += len(words) + 1


def labelled(split: str, flags: set[int]) -> Iterator[Label]:
    """Open the external labels only for evaluation."""
    with (
        References(split) as refs,
        (PROSE / f"{split}.ids").open(encoding="utf-8") as f,
    ):
        pages = f.read().splitlines()
        count = unusable = 0
        for k, i, t in rows(split):
            for s in refs.links(i):
                count += 1
                a = choose(i, s, t)
                if a is None:
                    unusable += 1
                    continue
                yield Label(k, int(pages[i]), i, s.start, s.stop, a, t, i in flags)
    print("labels", count, "without an alphabetic anchor", unusable)


def panels(q: Label, obs: Observed) -> Iterator[str]:
    """Check the difficult cases separately, with overlap measured around the anchor."""
    yield "all"
    n = q.stop - q.start
    yield "one" if n == 1 else "several"
    if not q.repeated:
        yield "different"
    if q.repeated or obs.reused(q):
        return
    yield "clear"
    if n == 1:
        yield "clear_one"
        return
    yield "clear_several"
    if min(q.actual) > 0:
        yield "interior"
    if all(w.islower() for w in q.phrase):
        yield "lower"
    if all(w[0].isupper() for w in q.phrase):
        yield "upper"
    if q.source[q.anchor][0].islower():
        yield "lower_anchor"
    yield obs.classify(q)


@dataclass
class Result:
    """Document the paired effect of changing a rule on the very same references."""

    left: int = 0
    right: int = 0
    both: int = 0
    wins: int = 0
    losses: int = 0
    changes: Counter[int] = field(default_factory=Counter)

    def add(self, page: int, gold: Group, answer: Group, control: Group) -> None:
        """Compare competing spans and count changed successes by article."""
        self.left += gold[0] == answer[0]
        self.right += gold[1] == answer[1]
        self.both += gold == answer
        delta = int(gold == answer) - int(gold == control)
        if delta:
            self.wins += delta > 0
            self.losses += delta < 0
            self.changes[page] += delta

    def details(self) -> tuple[int, ...]:
        """Report page-level wins and losses, omitting ties."""
        return (
            self.left,
            self.right,
            self.both,
            self.wins,
            self.losses,
            sum(d > 0 for d in self.changes.values()),
            sum(d < 0 for d in self.changes.values()),
        )


@dataclass
class Panel:
    """Exact boundary scores over one group."""

    links: int = 0
    pages: set[int] = field(default_factory=set)
    result: dict[str, Result] = field(default_factory=lambda: defaultdict(Result))

    def add(self, q: Label, p: tuple[Group, ...]) -> None:
        """Count every choice including singletons and over-length labels."""
        self.links += 1
        self.pages.add(q.page)
        cap = p[METHODS.index("Capital")]
        for name, span in zip(METHODS, p, strict=True):
            self.result[name].add(q.page, q.actual, span, cap)
        for a, b in CONTRASTS:
            self.result[f"{a}/{b}"].add(
                q.page, q.actual, p[METHODS.index(a)], p[METHODS.index(b)]
            )


def score(split: str) -> None:
    """Tabulate the first effect of restoring label positions."""
    counts: dict[str, Panel] = defaultdict(Panel)
    obs = Observed(OUT / split)
    for q in labelled(split, omitted(split)):
        p = obs.guesses_at(q.key + q.anchor)
        for g in panels(q, obs):
            counts[g].add(q, p)
    print("panel links pages")
    print("rule left right both gains losses pages_up pages_down")
    for group, c in counts.items():
        print(group, c.links, len(c.pages))
        for k, s in c.result.items():
            print(k, *s.details())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    score(parser.parse_args().split)
