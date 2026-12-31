"""Pair the grouping decisions on the same openings after the vote is complete."""

from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass, field
from itertools import pairwise
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.returns.checks.grouping import METHODS, SIZE, ledger
from ai.training.prose.returns.checks.preflight import BASES, mapped

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.returns.checks.direct import Words

CONTRASTS = (
    ("literal", "position"),
    ("literal", "late"),
    ("position", "late"),
    ("position", "mass"),
    ("position", "written"),
    ("position", "offset"),
    ("position", "identity"),
    ("written", "any"),
    ("position", "raw_position"),
    ("written", "raw_written"),
    ("raw_position", "raw_mass"),
    ("raw_position", "raw_written"),
    ("raw_position", "raw_offset"),
    ("raw_position", "raw_identity"),
    ("raw_mass", "raw_written"),
)


class Reference(NamedTuple):
    """An author's reply and exposure indicators, used only by the scorer."""

    page: int
    truth: Words
    clear: bool
    new: bool


class Corpus:
    """Read eligible, identical and changed answers on the same original pages."""

    def __init__(self, base: Path, split: str) -> None:
        """Load all target rows including those with no exchange."""
        folder = base / "prose"
        self.words = mapped(folder / split / "text")
        self.start = mapped(folder / split / "starts")
        self.pages = mapped(folder / split / "pages")
        self.rows = mapped(folder / "overlap" / f"{split}.rows")
        self.seen = mapped(folder / "overlap" / f"{split}.six")
        self.row = 0
        self.n6 = sum(max(0, b - a - 7) for a, b in pairwise(self.start))
        if len(self.seen) != len(self.words) - len(self.pages) - 2 or len(
            self.rows
        ) != 2 * len(self.pages):
            raise ValueError("Inconsistent exposure files")

    def ref(self, i: int) -> Reference:
        """Read a six or the remaining words ending at End."""
        while self.start[self.row + 1] - 3 - self.row <= i:
            self.row += 1
        r = self.row
        start = i + r + 3
        truth = tuple(self.words[start : min(start + 6, self.start[r + 1])])
        clear = not (self.rows[2 * r] or self.rows[2 * r + 1])
        return Reference(self.pages[r], truth, clear, self.seen[i] == 0)


@dataclass
class Paired:
    """Accumulate changed requests in physical order and preserve per-page signs."""

    first: int = 0
    added: int = 0
    removed: int = 0
    six: int = 0
    win: int = 0
    loss: int = 0
    clear_win: int = 0
    clear_loss: int = 0
    new_win: int = 0
    new_loss: int = 0
    first_n: int = 0
    first_win: int = 0
    first_loss: int = 0
    previous: int = -1
    net: Counter[int] = field(default_factory=Counter)

    def add(self, r: Reference, a: Words, b: Words) -> None:
        """Preserve the first changed reply on a page before checking the horizon."""
        if a == b:
            return
        initial = r.page != self.previous
        self.previous = r.page
        if a[0] != b[0]:
            self.first += 1
            self.added += r.truth[0] == b[0]
            self.removed += r.truth[0] == a[0]
        if len(r.truth) < 6 or not r.truth[-1]:
            return
        self.six += 1
        self.first_n += initial
        if r.truth == b:
            self.win += 1
            self.clear_win += r.clear
            self.new_win += r.new
            self.first_win += initial
            self.net[r.page] += 1
        if r.truth == a:
            self.loss += 1
            self.clear_loss += r.clear
            self.new_loss += r.new
            self.first_loss += initial
            self.net[r.page] -= 1

    def counts(self) -> Words:
        """Give positives and negatives separately."""
        return (
            self.first,
            self.added,
            self.removed,
            self.six,
            self.win,
            self.loss,
            self.clear_win,
            self.clear_loss,
            self.new_win,
            self.new_loss,
            self.first_n,
            self.first_win,
            self.first_loss,
            sum(x > 0 for x in self.net.values()),
            sum(x < 0 for x in self.net.values()),
        )


def labels(record: Words) -> dict[str, Words]:
    """Read each winner with and without applying the fallback to the literal vote."""
    plain = record[3:9]
    out = {"literal": plain, "late": record[-6:]}
    for k, name in enumerate(METHODS[1:], 1):
        a = 9 * k
        result = record[a + 3 : a + 9]
        out["raw_" + name] = result
        out[name] = result if record[a + 2] & 1 else plain
        if name == "written":
            out["any"] = result if record[a + 2] & 2 else plain
    return out


def indicators(record: Words, answers: dict[str, Words], tally: Counter[str]) -> None:
    """Separate winning a vote from changing what gets written."""
    f = record[11]
    tally["affected"] += 1
    if f & 1:
        tally["marked"] += 1
        tally["same_as_literal"] += answers["literal"] == answers["position"]
        if not f & 32:
            tally["same_as_own_donor"] += 1
            tally["same_as_own_donor_partial"] += bool(f & 16)
    elif answers["raw_position"] != answers["literal"]:
        tally["changed_unmarked"] += 1
    w = record[29]
    tally["written_mixed"] += bool(w & 2 and not w & 128)
    tally["written_earliest_unmarked"] += bool(w & 2 and not w & 1)
    tally["offset_different_spellings"] += bool(record[38] & 64)
    tally["identity_X_equals_Y"] += bool(record[47] & 8)


@dataclass
class Panel:
    """Keep whole and column decisions independent."""

    flags: Counter[str] = field(default_factory=Counter)
    contrasts: dict[tuple[str, str], Paired] = field(
        default_factory=lambda: {pair: Paired() for pair in CONTRASTS}
    )

    def add(self, record: Words, ref: Reference) -> None:
        """Compare all specified choices at the same visible cut."""
        answers = labels(record)
        indicators(record, answers, self.flags)
        for (a, b), value in self.contrasts.items():
            value.add(ref, answers[a], answers[b])

    def show(self, voice: str) -> None:
        """Preserve full event counts for each diagnostic comparison."""
        for name, count in sorted(self.flags.items()):
            print(voice, name, count)
        for (a, b), paired in self.contrasts.items():
            print(voice, a, b, *paired.counts())


def measure(data: str, split: str) -> None:
    """Count differences on the issued openings since omitted answers agree."""
    corpus = Corpus(BASES[data], split)
    whole = Panel()
    columns = Panel()
    previous = -1
    for row in SIZE.iter_unpack(mapped(ledger(data, split))):
        if row[0] <= previous:
            raise ValueError("Grouping result order")
        previous = row[0]
        ref = corpus.ref(previous)
        whole.add(row[1:61], ref)
        columns.add(row[61:], ref)
    print(data, split, "openings", len(corpus.seen), "six", corpus.n6)
    print("voice indicator count")
    print(
        "voice before after changed1 gained1 lost1 changed6 gained6 lost6 clear+ clear- new+ new- first6 first+ first- pages+ pages-"
    )
    whole.show("whole")
    columns.show("columns")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", choices=BASES.keys())
    parser.add_argument("--split", choices=["dev", "test"], default="dev")
    args = parser.parse_args()
    if args.split == "test" and args.data != "full":
        parser.error("The pilot and introductions use development only")
    measure(args.data, args.split)
