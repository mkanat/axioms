"""Recount every paired difference and identify the changes made by grouping."""

from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass, field
from itertools import pairwise
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.returns.checks.grouping import METHODS, SIZE, ledger
from ai.training.prose.returns.checks.measure import CONTRASTS
from ai.training.prose.returns.checks.preflight import BASES, mapped

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.prose.returns.checks.direct import Words


class Vote(NamedTuple):
    """Flags and final six words before the fallback."""

    flags: int
    reply: Words

    @property
    def marked(self) -> bool:
        """Whether the first contributor marked a transfer."""
        return bool(self.flags & 1)


def decode(panel: Words) -> tuple[dict[str, Vote], dict[str, Words]]:
    """Recover raw, unconditional and fallback replies separately."""
    by_key = {
        key: Vote(panel[at + 2], panel[at + 3 : at + 9])
        for key, at in zip(METHODS, range(0, 54, 9), strict=True)
    }
    plain = by_key["literal"].reply
    answers = {
        key: candidate.reply if candidate.marked else plain
        for key, candidate in by_key.items()
    }
    for key in METHODS[1:]:
        answers["raw_" + key] = by_key[key].reply
    written = by_key["written"]
    answers["any"] = written.reply if written.flags & 2 else plain
    answers["late"] = panel[54:60]
    return by_key, answers


class Author(NamedTuple):
    """The next position and any complete six, obtained from paragraph offsets."""

    request: int
    page: int
    first: int
    six: Words
    fresh: bool
    clear: bool


class Scorer:
    """Walk physical paragraphs, carrying a separate count of seen requests."""

    def __init__(self, base: Path, split: str) -> None:
        """Use the shared exposure indicators and text, independently of other scorers."""
        top = base / "prose"
        self.pages = mapped(top / split / "pages")
        self.starts = mapped(top / split / "starts")
        self.words = mapped(top / split / "text")
        self.prefix = mapped(top / "overlap" / f"{split}.six")
        self.overlap = mapped(top / "overlap" / f"{split}.rows")
        self.total = 0
        self.sixes = 0

    def author(self, i: int, r: int, start: int, length: int) -> Author:
        """Derive length before reading the reference, independently of recorded End."""
        visible = i - self.total + 1
        if not 1 <= visible <= length:
            raise ValueError(("Invalid request", i))
        pos = start + visible
        eligible = visible + 6 <= length
        if eligible == (self.prefix[i] == 0xFFFFFFFF):
            raise ValueError(("Exposure cutoff mismatch", i))
        six = tuple(self.words[pos : pos + 6]) if eligible else ()
        clear = max(self.overlap[2 * r], self.overlap[2 * r + 1]) == 0
        return Author(
            i, self.pages[r], self.words[pos], six, self.prefix[i] == 0, clear
        )

    def read(self, table: memoryview[int]) -> Iterator[tuple[Author, Words]]:
        """Walk the paragraph boundaries and consume all eligible records per row."""
        decisions = SIZE.iter_unpack(table)
        record = next(decisions, None)
        for row, (a, b) in enumerate(pairwise(self.starts)):
            if row and self.pages[row] < self.pages[row - 1]:
                raise ValueError(("Out of order pages", row))
            length = b - a - 1
            while record is not None and record[0] < self.total + length:
                yield self.author(record[0], row, a, length), record[1:]
                record = next(decisions, None)
            self.total += length
            self.sixes += max(0, length - 6)
        if record is not None or self.total != len(self.prefix):
            raise ValueError("Scoring rows do not align with the decisions")


@dataclass
class Difference:
    """Score gains from disagreements using article membership for first occurrences."""

    counts: list[int] = field(default_factory=lambda: [0] * 13)
    articles: dict[int, int] = field(default_factory=dict)
    earliest: dict[str, int] = field(default_factory=dict)

    def add(self, r: Author, before: Words, after: Words) -> None:
        """Visit a changed reply before filtering on remaining length."""
        initial = r.page not in self.articles
        self.articles.setdefault(r.page, 0)
        totals = self.counts
        if before[0] != after[0]:
            totals[0] += 1
            totals[1] += r.first == after[0]
            totals[2] += r.first == before[0]
        if not r.six:
            return
        totals[3] += 1
        totals[10] += initial
        if r.six not in {before, after}:
            return
        loss = int(r.six == before)
        totals[4 + loss] += 1
        totals[6 + loss] += r.clear
        totals[8 + loss] += r.fresh
        totals[11 + loss] += initial
        self.articles[r.page] += 1 - 2 * loss
        if r.clear:
            key = "loss" if loss else "gain"
            self.earliest.setdefault(key, r.request)
            if r.fresh:
                self.earliest.setdefault("new_" + key, r.request)

    def result(self) -> Words:
        """Report the signs of the within-article sums."""
        scores = self.articles.values()
        return (*self.counts, sum(x > 0 for x in scores), sum(x < 0 for x in scores))


def merging(a: Vote, b: Vote, *, positions: bool) -> str:
    """Classify a *changed whole winner* after coarsening its voting key."""
    tie = "tie" if (a.flags | b.flags) & 4 else "strict"
    if not b.flags & 2:
        raise ValueError("A wholly literal answer cannot become the new whole winner")
    if positions:
        if not b.flags & 128:
            raise ValueError("A Mass group cannot mix transfers and literal votes")
        name = "positions"
    elif b.flags & 128:
        name = "boundaries"
    else:
        name = "marked_first" if b.marked else "unmarked_first"
    return f"{name}_{tie}"


def transitions(
    v: dict[str, Vote], answers: dict[str, Words]
) -> Iterator[tuple[str, Words, Words]]:
    """Explain each changed grouping and each switch under fallback."""
    p, m, w = v["position"], v["mass"], v["written"]
    if p.reply != m.reply:
        yield merging(p, m, positions=True), p.reply, m.reply
    if m.reply != w.reply:
        yield merging(m, w, positions=False), m.reply, w.reply
    if answers["position"] != answers["written"]:
        gate = ("neither", "position", "written", "both")[
            int(p.marked) + 2 * int(w.marked)
        ]
        reason = "same" if p.reply == w.reply else "different"
        yield f"gate_{gate}_{reason}", answers["position"], answers["written"]


def indicators(v: dict[str, Vote]) -> tuple[str, ...]:
    """Decode the diagnostic flags without consulting either the author or fallback."""
    p, w = v["position"], v["written"]
    plain = v["literal"].reply
    facts = ["affected"]
    if p.marked:
        facts.append("marked")
        if p.reply == plain:
            facts.append("same_as_literal")
        if p.flags & 32 == 0:
            facts.append("same_as_own_donor")
            if p.flags & 16:
                facts.append("same_as_own_donor_partial")
    elif p.reply != plain:
        facts.append("changed_unmarked")
    if w.flags & 130 == 2:
        facts.append("written_mixed")
    if w.flags & 3 == 2:
        facts.append("written_earliest_unmarked")
    if v["offset"].flags & 64:
        facts.append("offset_different_spellings")
    if v["identity"].flags & 8:
        facts.append("identity_X_equals_Y")
    return tuple(facts)


class Verifier:
    """Check every primary paired result while reporting whole-vote changes by type."""

    def __init__(self) -> None:
        """Make one independent tally per comparison."""
        self.all_counts = {
            (voice, a, b): Difference()
            for voice in ("whole", "columns")
            for a, b in CONTRASTS
        }
        self.details: dict[str, Difference] = {}
        self.seen: Counter[tuple[str, str]] = Counter()

    def record(self, voice: str, r: Author, panel: Words) -> None:
        """Fill all repeated measures on one opening."""
        v, answers = decode(panel)
        for flag in indicators(v):
            self.seen[(voice, flag)] += 1
        for a, b in CONTRASTS:
            if answers[a] != answers[b]:
                self.all_counts[(voice, a, b)].add(r, answers[a], answers[b])
        if voice == "whole":
            for description, before, after in transitions(v, answers):
                if description not in self.details:
                    self.details[description] = Difference()
                self.details[description].add(r, before, after)

    def compare(self, score: Path, corpus: Scorer) -> None:
        """Require the original paired report to match every independently derived field."""
        header, _, keys, *rows = score.read_text(encoding="utf-8").splitlines()
        n = header.split()
        if int(n[3]) != corpus.total or int(n[5]) != corpus.sixes:
            raise ValueError("Denominator mismatch")
        for row in rows:
            if len(row.split()) == 3:
                voice, label, count = row.split()
                if self.seen.pop((voice, label), 0) != int(count):
                    raise ValueError(("Different indicator", row))
                continue
            voice, a, b, *counts = row.split()
            expected = self.all_counts.pop((voice, a, b)).result()
            if tuple(map(int, counts)) != expected:
                raise ValueError(("Different score", row, expected))
        if self.all_counts or self.seen:
            raise ValueError("Missing comparisons")
        print(header)
        print(
            "category",
            *keys.split()[3:],
            "first_clear_gain first_clear_loss first_clear_new_gain first_clear_new_loss",
        )
        for label, d in sorted(self.details.items()):
            examples = [
                d.earliest.get(key, "-")
                for key in ("gain", "loss", "new_gain", "new_loss")
            ]
            print(label, *d.result(), *examples)


def check(data: str, split: str, score: Path) -> None:
    """Verify the full paired report, then show the grouping diagnostics."""
    corpus = Scorer(BASES[data], split)
    test = Verifier()
    for r, row in corpus.read(mapped(ledger(data, split))):
        test.record("whole", r, row[:60])
        test.record("columns", r, row[60:])
    test.compare(score, corpus)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", choices=BASES.keys())
    parser.add_argument("score", type=Path)
    parser.add_argument("--split", choices=["dev", "test"], default="dev")
    args = parser.parse_args()
    check(args.data, args.split, args.score)
