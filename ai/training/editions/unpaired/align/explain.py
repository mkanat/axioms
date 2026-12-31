"""Reconstruct both contests for a word link and the passage it helped recover."""

from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.editions.discover.bridges import read
from ai.training.editions.discover.common import lines
from ai.training.editions.discover.occurrences import associations
from ai.training.editions.discover.trace import Rule, importance
from ai.training.editions.unpaired.align.audit import eligible

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.editions.discover.common import Pair, Positions, Words


class Example(NamedTuple):
    """A previously selected training passage pair and the proposed word link."""

    event: str
    i: int
    j: int
    link: Pair


def examples(trace: Path) -> Iterator[Example]:
    """Use only the selected cases in the completed intervention record."""
    event = ""
    link = None
    i = None
    with trace.open(encoding="utf-8") as stream:
        for line in stream:
            fields = line.split()
            if not fields:
                continue
            if fields[0] in {"gain", "loss"}:
                event = fields[0]
            elif fields[0] == "learned":
                link = fields[1], fields[2]
            elif fields[0] == "left":
                i = int(fields[1])
            elif fields[0] == "right":
                if not event or i is None or link is None:
                    raise ValueError("Incomplete trace")
                yield Example(event, i, int(fields[1]), link)
                link = i = None
    if i is not None or link is not None:
        raise ValueError("Truncated intervention")


class Choice(NamedTuple):
    """Report one exact, unreduced score."""

    label: str
    n: int
    d: int

    @property
    def score(self) -> Fraction:
        """Use exact fractions in every comparison."""
        return Fraction(self.n, self.d)

    def show(self) -> str:
        """Include the count, denominator and identity of the competitor."""
        return f"{self.label} {self.n}/{self.d}"


def strongest(items: Iterable[Choice]) -> list[Choice]:
    """Report all highest competitors, including a possible tie."""
    best: list[Choice] = []
    for item in items:
        if not best or item.score > best[0].score:
            best = [item]
        elif item.score == best[0].score:
            best.append(item)
    return best


def display(items: list[Choice]) -> str:
    """Represent a missing competitor separately from a zero score."""
    return " | ".join(t.show() for t in items) or "none"


def substitutes(path: Path, link: Pair) -> Iterator[str]:
    """Show the best alternative partners for either word in the first inventory."""
    selected = None
    left, right = link
    alternatives: dict[str, list[Choice]] = {"left": [], "right": []}
    with path.open(encoding="utf-8") as f:
        for line in f:
            x, y, a, b, used, _, _, n, *_ = line.split()
            if int(n) < 2:
                continue
            item = Choice(f"{x} {y}", int(n), int(a) + int(b))
            if (x, y) == link and used == "1":
                selected = item
            elif x == left:
                alternatives["left"].append(item)
            elif y == right:
                alternatives["right"].append(item)
    if selected is None:
        raise ValueError("Missing word link in first inventory")
    yield "learned " + selected.show()
    for side, choices in alternatives.items():
        best = strongest(choices)
        if best and best[0].score >= selected.score:
            raise ValueError("The word partner had a tied or better competitor")
        yield f"word rival {side} {display(best)}"


@dataclass
class Contest:
    """Compete one fixed left occurrence and one fixed right occurrence separately."""

    left: list[Words]
    right: list[Words]
    narrow: set[str]

    @classmethod
    def load(cls, align: Path) -> Contest:
        """Restore the two anonymous word lists and the uncommon-origin test."""
        a, b = (lines(align / f"{side}.txt", "full", 0) for side in ("left", "right"))
        n, m = (Counter(w for row in side for w in set(row)) for side in (a, b))
        return cls(
            a, b, {w for w, k in (n | m).items() if 32 * k <= max(len(a), len(b))}
        )

    def rivals(self, case: Example, rule: Rule, *, left: bool) -> Iterator[Choice]:
        """Check every possible rival with two distinct uncommon target words."""
        source, held, options = (
            (self.left[case.i], case.j, self.right)
            if left
            else (self.right[case.j], case.i, self.left)
        )
        words = self.narrow.intersection(source)
        links = rule.links if left else {(v, u) for u, v in rule.links}
        available = words | {v for u, v in links if u in words and v in self.narrow}
        for index, candidate in enumerate(options):
            if index == held or len(available.intersection(candidate)) < 2:
                continue
            a, b = (source, candidate) if left else (candidate, source)
            match = rule.compare(a, b)
            if eligible(a, b, match.path, self.narrow):
                yield Choice(str(index), match.score, match.total)

    def trial(self, case: Example, rule: Rule, recorded: Positions) -> Iterator[str]:
        """Verify the path, eligibility and both competitors under this permission."""
        x, y = self.left[case.i], self.right[case.j]
        trial = rule.compare(x, y)
        if rule.name == "second" and trial.path != recorded:
            raise ValueError("Selected path differs from recorded positions")
        qualifies = eligible(x, y, trial.path, self.narrow)
        beats = qualifies
        rivals = []
        for left in (True, False):
            best = strongest(self.rivals(case, rule, left=left))
            rivals.append(display(best))
            if best and best[0].score >= Fraction(trial.score, trial.total):
                beats = False
        if (rule.name == "second" and not beats) or (
            rule.name == "without" and qualifies
        ):
            raise ValueError("Failed to verify the reported necessary origin")
        if rule.name == "literal" and beats:
            raise ValueError("This passage was already recovered by literal matching")
        yield f"{rule.name} {trial.score}/{trial.total} eligible {int(qualifies)} chosen {int(beats)}"
        yield f"passage rival left {rivals[0]}"
        yield f"passage rival right {rivals[1]}"
        for i, j in trial.path:
            weight = min(rule.weights[x[i]], rule.weights[y[j]])
            uncommon = x[i] in self.narrow and y[j] in self.narrow
            yield f"at {i} {x[i]} {j} {y[j]} votes {weight} uncommon {int(uncommon)}"


def explain(align: Path, trace: Path) -> Iterator[str]:
    """Compare the active link with literal, single-permission and omission trials."""
    rows = Contest.load(align)
    weights = importance(rows.left, rows.right)
    literal: set[Pair] = set()
    links = read(align / "edge.words")
    paths = {(i, j): p for i, j, p in associations(align / "second.rows")}
    for case in examples(trace):
        yield f"{case.event} {case.i} {case.j}"
        yield from substitutes(align / "first.counts", case.link)
        for name, allowed in (
            ("literal", literal),
            ("second", links),
            ("alone", {case.link}),
            ("without", links - {case.link}),
        ):
            rule = Rule(name, allowed, *weights)
            yield from rows.trial(case, rule, paths[(case.i, case.j)])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("align", type=Path)
    parser.add_argument("trace", type=Path)
    args = parser.parse_args()
    for report in explain(args.align, args.trace):
        print(report)
