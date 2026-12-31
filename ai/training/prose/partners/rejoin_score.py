"""Evaluate fixed first choices, rejoining donors and continuation from x."""

from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import asdict, dataclass
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.prose.overlap.run import query
from ai.training.prose.partners.evaluate import write_table
from ai.training.prose.partners.outcomes import References
from ai.training.prose.partners.records import integers, panels
from ai.training.prose.partners.rejoin import SIX, VARIANTS, arms, replies

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.literal.audit import Words
    from ai.training.prose.partners.outcomes import Case
    from ai.training.prose.partners.rejoin import Proposal


PAIRS = (
    *((name, "original") for name in VARIANTS[1:]),
    ("joint", "one"),
    ("joint", "shift"),
    ("joint", "column"),
    ("joint", "strict"),
    ("two", "one"),
    ("bridge", "late"),
    ("bridge", "last"),
    ("bridge", "early"),
)


def unseen(base: Path, split: str) -> set[Words]:
    """Issue one exact training search for every distinct real six proposed."""
    work = base / "prose" / "partners"
    source = work / f"{split}.assembled"
    matches = work / f"{split}.found"
    unique = sorted(
        {
            item.words
            for _, _, items in replies(work / f"{split}.rejoin")
            for item in items.values()
            if item.words[-1]
        }
    )
    if not unique:
        return set()
    with source.open("wb") as stream:
        for words in unique:
            stream.write(SIX.pack(*words))
    query(source, matches, base)
    return {w for w, pos in zip(unique, integers(matches), strict=True) if not pos}


@dataclass(slots=True)
class Score:
    """Count correct prefixes and genuinely unobserved completions."""

    n: int = 0
    active: int = 0
    first: int = 0
    n2: int = 0
    two: int = 0
    n3: int = 0
    three: int = 0
    n6: int = 0
    six: int = 0
    full: int = 0
    issued6: int = 0
    new6: int = 0
    recovered_new: int = 0

    def add(self, t: Case, reply: Proposal, novel: set[Words]) -> None:
        """Test exact positions with and without an early End."""
        w = reply.words
        self.n += 1
        self.active += bool(reply.active)
        self.first += w[0] == t.words[0]
        if t.words[1]:
            self.n2 += 1
            self.two += t.words[:2] == w[:2]
        if t.words[2]:
            self.n3 += 1
            self.three += t.words[:3] == w[:3]
        if t.words[-1]:
            self.n6 += 1
            self.six += t.words == w
        self.full += w == t.words
        self.issued6 += bool(w[-1])
        if w in novel:
            self.new6 += 1
            self.recovered_new += w == t.words
            if w == t.words and t.six_seen:
                raise ValueError("Conflicting author exposure for an assembled six")

    def columns(self) -> dict[str, int]:
        """Publish raw counts including exact denominators."""
        return asdict(self)


@dataclass(slots=True)
class Change:
    """Matched replies over equal sets of starting ballots."""

    n: int = 0
    changed: int = 0
    up2: int = 0
    down2: int = 0
    up3: int = 0
    down3: int = 0
    n6: int = 0
    up6: int = 0
    down6: int = 0
    up_full: int = 0
    down_full: int = 0

    def add(self, t: Case, a: Words, b: Words) -> None:
        """Track gains and losses of each later exact run."""
        self.n += 1
        self.n6 += bool(t.words[-1])
        if a == b:
            return
        self.changed += 1
        if t.words[1] and a[:2] != b[:2]:
            self.up2 += a[:2] == t.words[:2]
            self.down2 += b[:2] == t.words[:2]
        if t.words[2] and a[:3] != b[:3]:
            self.up3 += a[:3] == t.words[:3]
            self.down3 += b[:3] == t.words[:3]
        if t.words[-1]:
            self.up6 += a == t.words
            self.down6 += b == t.words
        self.up_full += a == t.words
        self.down_full += b == t.words

    def columns(self) -> dict[str, int]:
        """Report all comparisons before restricting attention to changes."""
        return asdict(self)


class Evaluation:
    """Score the same sets of proposals for both starting ballots."""

    def __init__(self, base: Path, split: str) -> None:
        """Check all issued proposals before recovering the author."""
        self.novel = unseen(base, split)
        self.refs = References(base, split)
        self.totals: dict[tuple[str, str, str], Score] = defaultdict(Score)
        self.pairs: dict[tuple[str, str, str, str], Change] = defaultdict(Change)

    def record(
        self, t: Case, arm: str, proposals: dict[str, Proposal], *, fresh: bool
    ) -> None:
        """Include failures to find an extra witness before isolating overlap."""
        labels = ["all"]
        if fresh:
            labels.append("new_first")
        if t.clear:
            labels.append("clear")
        original = proposals["original"].words
        if original in self.novel:
            raise ValueError("No training support for original donor")
        for name, item in proposals.items():
            if item.words[0] != original[0]:
                raise ValueError("First choice changed")
            for scope in labels:
                self.totals[(arm, scope, name)].add(t, item, self.novel)
        for name, other in PAIRS:
            a, b = proposals[name], proposals[other]
            for scope in labels:
                self.pairs[(arm, name, other, scope)].add(t, a.words, b.words)
            if a.active and (b.active or other == "original"):
                self.pairs[(arm, name, other, "active")].add(t, a.words, b.words)

    def save(self, work: Path, split: str) -> None:
        """Save the evidence on whole sequences and active comparisons."""
        write_table(work / f"{split}.rejoin.tsv", "arm scope variant", self.totals)
        write_table(
            work / f"{split}.rejoin-pairs.tsv", "arm variant control scope", self.pairs
        )


def run(base: Path, split: str) -> None:
    """Read completed opening decisions and references in the same order."""
    work = base / "prose" / "partners"
    results = Evaluation(base, split)
    stream = replies(work / f"{split}.rejoin")
    for p in panels(work, split):
        for arm, name in arms(p):
            number, group, offers = next(stream)
            w = p.choice(name)
            if (p.number, arm, w) != (number, group, offers["original"].words):
                raise ValueError("Mismatched opening or original ballot")
            fresh = not results.refs.followers.has(p.x, w[0])
            results.record(results.refs.recover(p), arm, offers, fresh=fresh)
    if next(stream, None) is not None:
        raise ValueError("Unexpected extra ballots")
    results.save(work, split)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    run(ROOT / "prose" / "pilot" if args.pilot else ROOT, args.split)
