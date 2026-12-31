"""Measure the pilot omissions if all lower-length and cost caps are removed."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from struct import Struct
from typing import TYPE_CHECKING, NamedTuple

from .replay import GAP, LONGEST, PILOT, Site, Training, decide, read

if TYPE_CHECKING:
    from pathlib import Path

    from .replay import Decision, Words

PACKED = Struct("<7I")
RULES = ("firm.column", "main.whole")


def literal(train: Training, key: Words) -> Decision:
    """Vote on all occurrences of the literal ending in physical order."""
    width = len(key)
    sites = [
        Site(p, width, 0)
        for p in train.index[key[-3:]]
        if train.text[p + 1 - width : p + 1] == key
    ]
    return decide(train, sites)


def region(size: int, lower: int, needed: int) -> str:
    """Classify each cut before finding any aligned sites."""
    if size < needed:
        return "short"
    if needed > LONGEST:
        return "long"
    if not lower:
        return "blocked"
    return "later" if lower > needed else "direct"


class Pair(NamedTuple):
    """Old and proposed continuations recorded before checking the author."""

    rule: str
    kept: bool
    old: Words
    proposed: Words


@dataclass
class Bounds:
    """Compare exact unconstrained endings with the two emitted rules."""

    train: Training
    widths: bytes
    tally: dict[str, Counter[str]] = field(default_factory=dict)
    seen: dict[Words, Decision] = field(default_factory=dict)
    outputs: dict[str, bytearray] = field(default_factory=dict)
    pairs: dict[int, list[Pair]] = field(default_factory=dict)
    i: int = 0

    def record(
        self, i: int, key: Words, tally: Counter[str], choice: Decision, *, kept: bool
    ) -> None:
        """Verify every full and sparse assignment, including immediate End."""
        if key not in self.seen:
            self.seen[key] = literal(self.train, key)
        one = self.seen[key]
        if not one.n or choice.length < len(key) + 2:
            raise ValueError(f"Inconsistent literal evidence at cut {i}")
        use_column = choice.first_votes >= 2 or choice.length >= len(key) + 3
        for rule, p, old in zip(
            RULES,
            (choice.column if use_column else 0, choice.whole),
            (one.column, one.whole),
            strict=True,
        ):
            if not p:
                continue
            new = self.train.reply(p)
            previous = self.train.reply(old)
            self.pairs.setdefault(i, []).append(Pair(rule, kept, previous, new))
            change = new != previous
            action = "kept" if kept else "lost"
            tally[f"{rule}.{action}"] += 1
            tally[f"{rule}.{action}.changes"] += change
            if kept:
                row = PACKED.pack(i, *new)
                self.outputs.setdefault(rule, bytearray()).extend(row)
                if change:
                    self.outputs.setdefault(rule + ".changes", bytearray()).extend(row)

    def check(self, q: Words) -> None:
        """Read every alignable site, including those excluded by the cap."""
        i, self.i = self.i, self.i + 1
        w = self.train.width(q)
        needed, lower = w + 2, self.widths[i]
        kind = region(len(q), lower, needed)
        tally = self.tally.setdefault(kind, Counter())
        tally["cuts"] += 1
        if kind == "short":
            return
        sites = self.train.sites(q, needed)
        retained = [s for s in sites if lower and s.length >= lower]
        tally["sites"] += len(sites)
        tally["kept"] += len(retained)
        tally["affected"] += len(retained) < len(sites)
        tally["lost_all"] += bool(sites) and not retained
        joint = [s for s in sites if s.distance > 1]
        tally["joint_sites"] += len(joint)
        tally["kept_joint_sites"] += sum(s.distance > 1 for s in retained)
        if joint:
            length = max(s.length for s in joint)
            winners = [s for s in joint if s.length == length]
            choice = decide(self.train, winners)
            keep = lower != 0 and length >= lower
            self.record(i, q[-w:], tally, choice, kept=keep)

    def report(self) -> None:
        """Require byte-identical output on every pilot cut."""
        if self.i != len(self.widths):
            raise ValueError("Inconsistent width count")
        for rule in RULES:
            for suffix in ("", ".changes"):
                name = rule + suffix
                if (
                    self.outputs.get(name, bytearray())
                    != (GAP / "pilot" / name).read_bytes()
                ):
                    raise ValueError(f"Unreproducible output for {name}")
        total: Counter[str] = Counter()
        for kind, tally in sorted(self.tally.items()):
            total.update(tally)
            print(kind, *sorted(tally.items()))
        print("total", *sorted(total.items()))

    def compare(self, path: Path) -> None:
        """Score only after finishing every pilot decision and ledger comparison."""
        groups: dict[tuple[str, bool], Counter[str]] = {}
        i = 0
        for row in read(path):
            q = self.train.encode(row)
            for cut in range(1, len(q) + 1):
                for pair in self.pairs.get(i, []):
                    key = pair.rule, pair.kept
                    c = groups.setdefault(key, Counter())
                    c["assigned"] += 1
                    size = 1 if pair.rule == "firm.column" else 6
                    if size == 6 and cut + 6 > len(q):
                        continue
                    answer = q[cut : cut + size] or (0,)
                    a, b = pair.old[:size], pair.proposed[:size]
                    c["eligible"] += 1
                    c["different"] += a != b
                    c["gain"] += b == answer and a != answer
                    c["loss"] += b != answer and a == answer
                i += 1
        if i != len(self.widths):
            raise ValueError("Incomplete scoring")
        for (rule, kept), counts in sorted(groups.items()):
            print(rule, "kept" if kept else "lost", *sorted(counts.items()))


def audit() -> None:
    """Run solely against raw pilot paragraphs and outputs under review."""
    source = PILOT / "links"
    train = Training(read(source / "train.txt"))
    bounds = Bounds(train, (GAP / "pilot" / "widths").read_bytes())
    for row in read(source / "dev.txt"):
        q = train.encode(row)
        for cut in range(1, len(q) + 1):
            bounds.check(q[:cut])
    bounds.report()
    bounds.compare(source / "dev.txt")


if __name__ == "__main__":
    audit()
