"""Propose one reordering using only the words of an earlier paragraph."""

from __future__ import annotations

import subprocess
from dataclasses import dataclass, field
from fractions import Fraction
from typing import TYPE_CHECKING, NamedTuple

from ai.training.revisions.movement.data import (
    observations,
)
from ai.training.revisions.movement.frames import END, START, Rule, shape

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator, Sequence
    from pathlib import Path

    from ai.training.revisions.movement.data import (
        Pieces,
        Words,
    )

type Surround = tuple[Words, Words, Words, Words, Words, Words]
type Rank = tuple[Fraction, int, int, int]
METHODS = (
    "all",
    "count",
    "literal",
    "roles",
    "single",
    "bare",
    "near",
    "ten",
    "slots",
    "whole",
)


def surround(p: Pieces) -> Surround:
    """Describe the stationary and changed columns independently of the movers."""
    return p.u, p.m, p.v, p.p, p.n, p.q


@dataclass(slots=True)
class Placements:
    """Track each Collection's side of a crossing independently."""

    x: set[Words] = field(default_factory=set)
    y: set[Words] = field(default_factory=set)
    joint: set[tuple[Words, Words]] = field(default_factory=set)


class Roles:
    """Look up evidence that a particular Mass can occupy a moving position."""

    def __init__(self, source: Path, rules: Sequence[Rule]) -> None:
        """Read training placements with the same outside and intervening Masses."""
        self.placements = {surround(r.frame.parts): Placements() for r in rules}
        with source.open(encoding="utf-8") as f:
            for event in observations(f):
                p = event.parts
                item = self.placements.get(surround(p))
                if item is not None:
                    item.x.add(p.x)
                    item.y.add(p.y)
                    item.joint.add((p.x, p.y))

    def status(self, p: Pieces) -> str:
        """Distinguish earlier exchanges from recombination of independently moving parts."""
        item = self.placements[surround(p)]
        if (p.x, p.y) in item.joint:
            return "seen"
        if p.x in item.x and p.y in item.y:
            return "both"
        if p.x in item.x or p.y in item.y:
            return "one"
        return "neither"


def surface(row: Words) -> str:
    """Use spaces to enforce exact token boundaries at both ends."""
    return " " + " ".join(row) + " "


def bounded(old: Words, at: int, p: Pieces, new: Words) -> Words:
    """Put the replacement between the two original two-position flanks."""
    end = at + len(p.old)
    left = old[at - 2 : at] if at >= 2 else (START, *old[:at])
    right = old[end : end + 2] if end + 2 <= len(old) else (*old[end:], END)
    return left + new + right


def count(row: str, block: Words) -> int:
    """Distinguish zero, one and several occurrences, including overlaps."""
    boundary = surface(block)
    i = row.find(boundary)
    if i == -1:
        return 0
    return 1 + int(row.find(boundary, i + 1) != -1)


def eligible(p: Pieces, row: str, old: Words, at: int) -> bool:
    """Check only old text, including whether the proposed local result is already there."""
    a, b = p.old, p.new
    if a[0] == b[0] or a[-1] == b[-1]:
        return False
    for piece in (p.x, p.y):
        if not any(
            a.count(w) == b.count(w) == 1
            and any(c.isascii() and c.isalnum() for c in w)
            for w in piece
        ):
            return False
    return count(row, bounded(old, at, p, a)) == 1 and not count(
        row, bounded(old, at, p, b)
    )


class Choice(NamedTuple):
    """A compact answer, reproducible from the training rule and old text."""

    rule: int
    at: int


class Evidence:
    """Count movement support on pages where the old pattern is available."""

    def __init__(self, catalogue: Path, counts: Path) -> None:
        """Verify all exact fractions and rule identities before reading queries."""
        with catalogue.open(encoding="utf-8") as f:
            self.rules = [Rule.read(s) for s in f]
        with catalogue.with_suffix(".proof").open(encoding="utf-8") as f:
            completed = {r.frame: r.pages for r in map(Rule.read, f)}
        self.complete: list[int] = []
        self.unchanged: list[int] = []
        self.pages: list[int] = []
        self.rank: list[Rank] = []
        with counts.open(encoding="ascii") as f:
            for r, line in zip(self.rules, f, strict=True):
                pages, sites, kept = map(int, line.split())
                whole = completed.get(r.frame, 0)
                if whole > r.pages or kept > pages:
                    raise ValueError("Inconsistent whole paragraph count")
                self.complete.append(whole)
                self.unchanged.append(kept)
                if pages < r.pages or sites < r.count or sites < pages:
                    raise ValueError("Observed more movements than source matches")
                self.pages.append(pages)
                self.rank.append(
                    (
                        Fraction(r.pages, pages),
                        r.pages,
                        r.frame.exact,
                        len(r.frame.parts.old),
                    )
                )

    def prefers(self, c: Choice, d: Choice, *, frequency: bool = False) -> bool:
        """Use earliest starting column then training order for a final tie."""
        x, y = self.rank[c.rule], self.rank[d.rule]
        if frequency and x[1] != y[1]:
            return x[1] > y[1]
        if x != y:
            return x > y
        return (c.at, c.rule) < (d.at, d.rule)

    def decisive(self, choices: Iterable[Choice]) -> Choice | None:
        """Consider only whole gains and whole losses. A page can supply both."""

        def key(c: Choice) -> tuple[Fraction, int, Rank, int, int]:
            gain = self.complete[c.rule]
            kept = self.unchanged[c.rule]
            return Fraction(gain, gain + kept), gain, self.rank[c.rule], -c.at, -c.rule

        return max(
            (c for c in choices if self.complete[c.rule] > self.unchanged[c.rule]),
            key=key,
            default=None,
        )

    def best(
        self, candidates: Iterable[Choice], *, frequency: bool = False
    ) -> Choice | None:
        """Choose one by support share or by unadjusted page count."""
        winner = None
        for c in candidates:
            if winner is None or self.prefers(c, winner, frequency=frequency):
                winner = c
        return winner


class Proposal(NamedTuple):
    """A candidate spelling and the most specific rule proposing it."""

    choice: Choice
    parts: Pieces


class Writer:
    """Use no proposed change when no earlier pattern fits."""

    def __init__(self, base: Path) -> None:
        """Load the made-on-training rule file, page counts and raw movements."""
        self.prior = Evidence(base.with_suffix(".rules"), base.with_suffix(".sites"))
        self.roles = Roles(base.with_suffix(".mov"), self.prior.rules)

    def available(self, old: Words, calls: Sequence[int]) -> Iterator[Proposal]:
        """Require a real match to the named spelling and case in every occupied column."""
        for code, at in zip(calls[::2], calls[1::2], strict=True):
            r = self.prior.rules[code].frame
            p = r.placement(old, at)
            if old[at : at + len(p.old)] != p.old:
                raise ValueError("Unexpected source interval")
            yield Proposal(Choice(code, at), p)

    def choose(self, old: Words, calls: Sequence[int]) -> list[Choice | None]:
        """Reconsider the same proposals under each ablation."""
        if not calls:
            return [None] * len(METHODS)
        row = surface((START, *old, END))
        valid: dict[tuple[int, Pieces], bool] = {}
        by_method: dict[str, list[Choice]] = {m: [] for m in METHODS}
        for choice, p in self.available(old, calls):
            key = choice.at, p
            if key not in valid:
                valid[key] = eligible(p, row, old, choice.at)
            if not valid[key]:
                continue
            r = self.prior.rules[choice.rule]
            by_method["all"].append(choice)
            by_method["count"].append(choice)
            by_method["literal" if r.frame.literal else "slots"].append(choice)
            if self.roles.status(p) in {"seen", "both"}:
                by_method["roles"].append(choice)
            if len(p.x) == len(p.y) == 1:
                by_method["single"].append(choice)
            width = max(len(r.frame.left), len(r.frame.right))
            if not width:
                by_method["bare"].append(choice)
            if width <= 1:
                by_method["near"].append(choice)
            if r.pages >= 10:
                by_method["ten"].append(choice)
        return [
            self.prior.decisive(by_method["all"])
            if key == "whole"
            else self.prior.best(options, frequency=key == "count")
            for key, options in by_method.items()
        ]


def score_pattern(rule: Rule, old: Words, at: int) -> bool:
    """Independently compare a selected rule to every visible token of its source."""
    f = rule.frame
    row = (START, *old, END)
    begin = at + 1 - len(f.left)
    if begin < 0 or begin + len(f.pattern) > len(row):
        return False
    return all(
        w == row[begin + i] or w == shape(row[begin + i])
        for i, w in enumerate(f.pattern)
    )


def locations(
    exe: Path, catalogue: Path, source: Path, output: Path, *, training: bool
) -> None:
    """Use the same pattern search for exposure and writing."""
    with source.open("rb") as f, output.open("wb") as out:
        subprocess.run(
            [exe, "count" if training else "issue", catalogue],
            stdin=f,
            stdout=out,
            check=True,
        )


def decide(writer: Writer, source: Path, matches: Path, target: Path) -> None:
    """Save one line per old paragraph before reading any of the new text."""
    totals = dict.fromkeys(METHODS, 0)
    with (
        source.open(encoding="utf-8") as f,
        matches.open(encoding="ascii") as locations,
        target.open("w", encoding="ascii") as output,
    ):
        for i, (text, line) in enumerate(zip(f, locations, strict=True)):
            k, *calls = map(int, line.split())
            if k != i or "\t" in text:
                raise ValueError("Expected only old plain paragraphs in order")
            words = tuple(text.split())
            selected = writer.choose(words, calls)
            fields = [str(i)]
            for method, c in zip(METHODS, selected, strict=True):
                if c is None:
                    fields.append("-")
                    continue
                if not score_pattern(writer.prior.rules[c.rule], words, c.at):
                    raise ValueError("Original row fails the chosen rule")
                fields.append(f"{c.rule},{c.at}")
                totals[method] += 1
            print(" ".join(fields), file=output)
    print("decisions", totals, flush=True)
