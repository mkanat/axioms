"""Use earlier positions to tell when a family member depends on another Mass."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import TYPE_CHECKING, NamedTuple

from ai.training.questions.discover import MIN_MOVE, rows
from ai.training.questions.families import Family, read
from ai.training.questions.run import Observations

if TYPE_CHECKING:
    from ai.training.questions.panel import Words


class Span(NamedTuple):
    """A unique family site and the context from one edge up to that site."""

    root: str
    anchors: Words


def contexts(family: Family, mark: str, variant: str) -> tuple[list[Span], list[Span]]:
    """Return contexts from Start and from End in otherwise identical rows."""
    left: list[Span] = []
    right: list[Span] = []
    for seq, _ in rows(mark, variant):
        i = family.site(seq)
        if i is not None:
            p, _ = family.parts[seq[i]]
            left.append(Span(p, seq[:i]))
            right.append(Span(p, seq[:i:-1]))
    return left, right


def count(spans: list[Span], stop: set[str]) -> dict[str, Counter[str]]:
    """Stop after the first earlier anchor, counting each Mass once per row."""
    observed: dict[str, Counter[str]] = defaultdict(Counter)
    for member, positions in spans:
        for h in dict.fromkeys(positions):
            observed[h][member] += 1
            if h in stop:
                break
    return observed


@dataclass
class Condition:
    """Check both coverage for this root and coverage for its alternatives."""

    anchors: set[str]
    yes: int
    yes_present: int
    no: int
    no_present: int

    @property
    def required(self) -> bool:
        """Require a majority for one and a minority for all others pooled."""
        return self.yes_present * 2 > self.yes and self.no_present * 2 < self.no


def condition(
    spans: list[Span],
    observed: dict[str, Counter[str]],
    member: str,
    *,
    ratio: int = 2,
    support: int = MIN_MOVE,
) -> Condition:
    """Find words with a repeated directional preference and measure their reach."""
    anchors = {
        h
        for h, c in observed.items()
        if c[member] >= support and c[member] > ratio * (c.total() - c[member])
    }
    yes = no = inside = outside = 0
    for p, w in spans:
        present = not anchors.isdisjoint(w)
        if p == member:
            yes += 1
            inside += present
        else:
            no += 1
            outside += present
    return Condition(anchors, yes, inside, no, outside)


def learned(
    spans: list[Span], member: str, *, ratio: int = 2, support: int = MIN_MOVE
) -> tuple[Condition, Condition]:
    """Realign once to remove incidental evidence beyond an earlier strong origin."""
    first = condition(spans, count(spans, set()), member, ratio=ratio, support=support)
    second = condition(
        spans, count(spans, first.anchors), member, ratio=ratio, support=support
    )
    return first, second


class Restrictions:
    """Hold competing estimates of dependence for each beginning and End."""

    def __init__(self, family: Family) -> None:
        """Keep graph and opening constant while varying the source of the condition."""
        self.family = family
        self.table: dict[str, dict[tuple[str, str], Condition]] = defaultdict(dict)
        _, v, w = family.roots
        for mark in ".?":
            left, right = contexts(family, mark, "full")
            other, _ = contexts(family, mark, "outside")
            for p in (v, w):
                key = mark, p
                first, second = learned(left, p)
                self.table["first"][key] = first
                self.table["realigned"][key] = second
                self.table["early"][key] = Condition(
                    first.anchors,
                    second.yes,
                    second.yes_present,
                    second.no,
                    second.no_present,
                )
                self.table["reversed"][key] = learned(right, p)[1]
                self.table["outside"][key] = learned(other, p)[1]
                self.table["looser"][key] = learned(left, p, ratio=1)[1]
                self.table["stricter"][key] = learned(left, p, ratio=3)[1]
                self.table["frequent"][key] = learned(left, p, support=50)[1]

    def choices(self, original: Words, base: Words, swap: Words) -> dict[str, Words]:
        """Preserve the input Mass unless its new arrangement lacks a required anchor."""
        picks = dict.fromkeys(self.table, base)
        picks["head"] = base
        if base == swap:
            return picks
        site = self.family.site(base)
        if site is None:
            raise ValueError("Expected the changed member")
        p, _ = self.family.parts[base[site]]
        key = base[-1], p
        for rule, table in self.table.items():
            cond = table[key]
            span = base[site + 1 : -1] if rule == "reversed" else base[:site]
            if cond.required and cond.anchors.isdisjoint(span):
                picks[rule] = swap
        primary = self.table["realigned"][key]
        head = original[0] if original[-1] == "?" else base[0]
        if primary.required and head not in primary.anchors:
            picks["head"] = swap
        return picks

    def extensions(self, mobile: set[str]) -> dict[str, str]:
        """Find a recurring extension of initial movers into statement anchors."""
        anchors = self.table["realigned"][(".", self.family.roots.end)].anchors
        forms: dict[str, list[tuple[str, str]]] = defaultdict(list)
        for a in sorted(mobile - anchors):
            for b in sorted(mobile & anchors):
                if b.startswith(a):
                    forms[b[len(a) :]].append((a, b))
        return {
            x: y for pairs in forms.values() if len(pairs) >= MIN_MOVE for x, y in pairs
        }


if __name__ == "__main__":
    book = Observations("full")
    learned_table = Restrictions(Family(read(), book.usage))
    print("Extensions", learned_table.extensions(book.mobile))
    for label, conditions in learned_table.table.items():
        for (end, member), decision in conditions.items():
            print(
                label,
                end,
                member,
                len(decision.anchors),
                decision.yes_present,
                decision.yes,
                decision.no_present,
                decision.no,
                decision.required,
            )
