"""Prepare independent masked readings. No answer can enter a movement decision."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from dataclasses import dataclass, field
from hashlib import sha256
from itertools import groupby
from typing import TYPE_CHECKING, NamedTuple

from ai.training.revisions.movement.data import pairs
from ai.training.revisions.movement.frames import END, START, loose
from ai.training.revisions.movement.neighbor.moving import Changes
from ai.training.revisions.movement.neighbor.scope import requests
from ai.training.revisions.movement.neighbor.width import WIDTHS
from ai.training.revisions.movement.run import Experiment
from ai.training.revisions.movement.score import results
from ai.training.revisions.movement.write import Writer, bounded, count, surface

if TYPE_CHECKING:
    from collections.abc import Iterator
    from fractions import Fraction
    from pathlib import Path

    from ai.training.revisions.movement.data import Pair, Pieces, Words
    from ai.training.revisions.movement.neighbor.scope import Request

SINGLES = ("hit", "stayed", "neither")
PAIRS = ("blocks", "reach")
READERS = ("p1", "p2", "q1", "q2")


class Case(NamedTuple):
    """The original passage and either one or two independent proposals."""

    group: str
    page: int
    row: int
    at: int
    old: str
    one: str
    other: str

    def key(self, purpose: str) -> bytes:
        """Sort by separate deterministic draws for sampling, masking and display."""
        return sha256(
            f"move/{purpose}/{self.group}/{self.page}/{self.row}/{self.at}".encode()
        ).digest()


def present(
    group: str, pair: Pair, reach: tuple[int, int], a: Words, b: Words = ()
) -> Case:
    """Mark the exact same visible region under both interventions."""
    start, end = reach

    def mark(interval: Words) -> str:
        return " ".join(
            (*pair.old[:start], "<CHANGE>", *interval, "</CHANGE>", *pair.old[end:])
        )

    return Case(
        group,
        pair.ref.page,
        pair.ref.old_row,
        start,
        mark(pair.old[start:end]),
        mark(a),
        mark(b) if b else "",
    )


def usable(pair: Pair) -> bool:
    """Limit reader load without filtering on vocabulary."""
    return 10 <= len(pair.old) <= 100


def strict(trial: Experiment) -> Iterator[Case]:
    """Include true and false positives with the original response rate masked."""
    writer = Writer(trial.movements)
    for row in results(trial, writer):
        r = row.replies["all"]
        if not r or not r.majority or not usable(row.pair) or (r.hit and r.stayed):
            continue
        name = "hit" if r.hit else "stayed" if r.stayed else "neither"
        at = r.choice.at
        yield present(name, row.pair, (at, at + len(r.p.old)), r.p.new)


class Block(NamedTuple):
    """A matched whole-block versus facing-position comparison."""

    rank: tuple[Fraction, int, bytes]
    family: Pieces
    pair: tuple[Words, Words]
    entry: Case


def blocks(trial: Experiment, used: set[int]) -> Iterator[Case]:
    """Favor well-supported moves on wholly unchanged passages, then diversify."""
    writer = Writer(trial.movements)
    candidates: list[Block] = []
    for row in results(trial, writer):
        pair = row.pair
        r = row.replies["all"]
        if not r or row.changed or not usable(pair) or pair.ref.page in used:
            continue
        p = r.p
        if any(w.isdecimal() for w in p.old) or p.new == p.facing:
            continue
        rate, pages, *_ = writer.prior.rank[r.choice.rule]
        if 100 * rate < 1:
            continue
        at = r.choice.at
        if count(surface((START, *pair.old, END)), bounded(pair.old, at, p, p.facing)):
            continue
        entry = present("blocks", pair, (at, at + len(p.old)), p.new, p.facing)
        order = (-rate, -pages, entry.key("sample"))
        candidates.append(Block(order, loose(p), (p.old, p.new), entry))
    cap: Counter[Pieces] = Counter()
    seen = set()
    for item in sorted(candidates, key=lambda k: k.rank):
        if item.entry.page in used or cap[item.family] >= 2 or item.pair in seen:
            continue
        cap[item.family] += 1
        seen.add(item.pair)
        yield item.entry


def lengths(r: Request) -> tuple[int, int]:
    """Compare the lead-origin extension plus capitalization with the learned width."""
    return r.widths[WIDTHS.index("cap_related")], r.widths[WIDTHS.index("learned")]


def reach(trial: Experiment) -> Iterator[Case]:
    """Compare competing endpoints with the same neighbor and original source."""
    label = Changes(trial.movements).label
    it = requests(trial.directory / f"{trial.split}.old.widths")
    req = next(it, None)
    with trial.paired(trial.split).open(encoding="utf-8") as f:
        for i, pair in enumerate(pairs(f)):
            while req and req.row == i:
                a, b = lengths(req)
                if a != b and pair.old == pair.new and usable(pair):
                    entry = compare(pair, req, label[req.neighbor], a, b)
                    if entry.one != entry.other and entry.old not in {
                        entry.one,
                        entry.other,
                    }:
                        yield entry
                req = next(it, None)


def compare(pair: Pair, r: Request, article: str, a: int, b: int) -> Case:
    """Expose the union of the two interventions on each reader's copy."""
    stop = r.start + max(a, b)
    x = pair.old[r.at + 1 : r.start]

    def proposal(w: int) -> Words:
        return (
            article,
            *pair.old[r.start : r.start + w],
            *x,
            *pair.old[r.start + w : stop],
        )

    return present("reach", pair, (r.at, stop), proposal(a), proposal(b))


@dataclass(slots=True)
class Draw:
    """Keep each page in one contrast only."""

    cases: list[Case] = field(default_factory=list)
    pages: set[int] = field(default_factory=set)

    def add(self, items: Iterator[Case], limit: int) -> None:
        """Accept the first eligible page in the predeclared order."""
        n = 0
        for s in items:
            if s.page in self.pages:
                continue
            self.cases.append(s)
            self.pages.add(s.page)
            n += 1
            if n == limit:
                break


def select(split: str) -> list[Case]:
    """Partition strict proposals, followed by the two paired interventions."""
    leads = Experiment("leads", split)
    chosen = Draw()
    limited = sorted(strict(leads), key=lambda s: s.key("sample"))
    for group in SINGLES:
        chosen.add((s for s in limited if s.group == group), 16)
    chosen.add(iter(sorted(reach(leads), key=lambda s: s.key("sample"))), 24)
    chosen.add(blocks(Experiment("pairs", split), chosen.pages), 24)
    return chosen.cases


class Key(NamedTuple):
    """Unmasked case identity and treatment, stored apart from the prompts."""

    group: str
    page: int
    row: int
    at: int
    primary: bool

    @classmethod
    def of(cls, s: Case, *, primary: bool) -> Key:
        """Store only coordinates and assigned alternative."""
        return cls(s.group, s.page, s.row, s.at, primary)


def masked(cases: list[Case], reader: str) -> Iterator[tuple[Key, str]]:
    """Counterbalance treatment across readers and reshuffle every presentation."""
    given: list[tuple[Case, bool]] = []
    for _, group in groupby(
        sorted(cases, key=lambda s: (s.group, s.key("assign"))), key=lambda s: s.group
    ):
        for i, s in enumerate(group):
            primary = (i % 2 == 0) == reader.startswith("p")
            if primary or s.other:
                given.append((s, primary))
    for j, (s, primary) in enumerate(
        sorted(given, key=lambda x: x[0].key(reader)), start=1
    ):
        visible = (
            f"{j} Original {s.old}\n{j} Proposed {s.one if primary else s.other}\n"
        )
        yield Key.of(s, primary=primary), visible


def write(cases: list[Case], folder: Path) -> None:
    """Write separate blinded packets with no metadata and no endpoints."""
    folder.mkdir(parents=True, exist_ok=True)
    for reader in READERS:
        key = []
        with (folder / reader).open("w", encoding="utf-8") as f:
            for k, text in masked(cases, reader):
                key.append(k)
                print(text, file=f)
        (folder / f"{reader}.json").write_text(json.dumps(key) + "\n", encoding="ascii")
        print(reader, len(key), "passages")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", choices=("dev", "test"), default="dev")
    args = parser.parse_args()
    folder = Experiment("leads", args.split).directory.parent / f"{args.split}.reading"
    cases = select(args.split)
    print(Counter(s.group for s in cases))
    write(cases, folder)
