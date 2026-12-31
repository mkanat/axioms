"""Check all sealed next-position offers against the actual future word."""

from __future__ import annotations

import json
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction
from itertools import chain
from typing import TYPE_CHECKING, NamedTuple

from ai.training.lexicon.observations.senses.assign import copies, selected
from ai.training.lexicon.observations.senses.decide import Prefix, prefixes
from ai.training.lexicon.observations.senses.propose import frames
from ai.training.lexicon.observations.senses.questions import material
from ai.training.lexicon.observations.senses.screen import WORK, ids

if TYPE_CHECKING:
    from collections.abc import Iterator

type Orders = list[list[int]]
type Choice = dict[str, Orders]
type Key = tuple[str, str, str, str, int]


class Offer(NamedTuple):
    """Complete tie sets through fifth place for one possible origin."""

    total: int
    distinct: int
    choices: dict[int, int]

    def credit(self, actual: int, places: int) -> Fraction:
        """Split any last place over the entire tie group."""
        if actual not in self.choices:
            return Fraction()
        count = self.choices[actual]
        above = sum(n > count for n in self.choices.values())
        equal = sum(n == count for n in self.choices.values())
        return Fraction(min(max(0, places - above), equal), equal)

    def check(self) -> None:
        """Reject an invalid set of offered positions."""
        values = list(self.choices.values())
        if len(values) >= 5 and min(values) != sorted(values, reverse=True)[4]:
            raise ValueError("Extra candidate beyond the fifth place tie")
        if (
            len(values) < min(5, self.distinct)
            or self.distinct < len(values)
            or sum(values) > self.total
            or bool(values) != bool(self.total)
        ):
            raise ValueError("Missing or inconsistent leading choices")


def offers() -> dict[Prefix, Offer]:
    """Recover each unconditional or restricted offer exactly once."""
    out: dict[Prefix, Offer] = {}
    with (WORK / "offers.tsv").open(encoding="ascii") as f:
        for line in f:
            origin, previous, n, distinct, *pairs = map(int, line.split())
            key = Prefix(origin, previous)
            item = Offer(n, distinct, dict(zip(pairs[::2], pairs[1::2], strict=True)))
            if len(item.choices) * 2 != len(pairs) or key in out:
                raise ValueError("Repeated candidate or table")
            item.check()
            out[key] = item
    return out


def decisions() -> dict[int, Choice]:
    """Preserve the earlier choice, its ties and all five control lists."""
    answer: dict[int, Choice] = {}
    with (WORK / "decisions.jsonl").open(encoding="ascii") as f:
        for line in f:
            key, record = json.loads(line)
            answer[key] = record
    return answer


def weight(groups: Orders) -> Iterator[tuple[int, Fraction]]:
    """Average over origins, giving each control draw equal weight."""
    for group in groups:
        share = Fraction(1, len(groups) * len(group))
        for index in group:
            yield index, share


class Credit(NamedTuple):
    """Expected credit for one prefix and one choice of origins."""

    score: Fraction
    available: Fraction
    matched: Fraction


class Answers(NamedTuple):
    """Use only the sealed lookups, individual candidate offers and decisions."""

    book: dict[Prefix, Offer]
    lookup: dict[int, Prefix]
    decisions: dict[int, Choice]
    actual: dict[int, int]

    def sources(self, first: int, second: int) -> Choice:
        """Also give the partner chosen by the other use, changing no visible token."""
        left = self.decisions[first]
        right = self.decisions[second]
        pairs = {self.lookup[i].origin: i for i in chain.from_iterable(left["all"])}
        if set(pairs) != {
            self.lookup[i].origin for i in chain.from_iterable(right["all"])
        }:
            raise ValueError("Different candidates for the same Mass")
        crossed = [
            [pairs[self.lookup[i].origin] for i in group] for group in right["selected"]
        ]
        return {**left, "crossed": crossed}

    def credit(self, query: int, orders: Orders, k: int, *, restrict: bool) -> Credit:
        """Test both offer rules with the same tie decisions."""
        score = Fraction()
        eligible = Fraction()
        matched = Fraction()
        for i, share in weight(orders):
            key = self.lookup[i]
            if restrict and self.book[key].total:
                entry = self.book[key]
                matched += share
            else:
                entry = self.book[Prefix(key.origin, 0)]
            if entry.total:
                eligible += share
            score += share * entry.credit(self.actual[query], k)
        return Credit(score, eligible, matched)


@dataclass
class Count:
    """Pair both decisions within each spelling, including failures to offer."""

    n: int = 0
    score: Fraction = Fraction()
    eligible: Fraction = Fraction()
    matched: Fraction = Fraction()
    wins: int = 0
    losses: int = 0
    added: Fraction = Fraction()
    missed: Fraction = Fraction()

    def add(self, row: list[Credit], selected: list[Credit]) -> None:
        """Record changes relative to using the selected partner on each occasion."""
        self.n += 1
        delta = Fraction()
        for first, other in zip(selected, row, strict=True):
            self.score += other.score
            self.eligible += other.available
            self.matched += other.matched
            delta += first.score - other.score
            if not other.score:
                self.added += first.score
            if not first.score:
                self.missed += other.score
        self.wins += delta > 0
        self.losses += delta < 0

    def write(self, key: Key) -> None:
        """Keep all two-use decisions in the denominator."""

        def show(amount: Fraction) -> str:
            return f"{float(amount):.5f}".rstrip("0").rstrip(".")

        print(
            *key,
            self.n,
            2 * self.n,
            show(self.eligible),
            show(self.matched),
            show(self.score),
            show(50 * self.score / self.n),
            self.wins,
            self.n - self.wins - self.losses,
            self.losses,
            show(self.added),
            show(self.missed),
            sep="\t",
        )


def report() -> None:
    """Join the withholding key and count each literal, selected and control offer."""
    inventory = material()
    candidates = frames()
    clean = {i for i, flag in copies().items() if flag.strict}
    tests = [(kind, x, row) for kind, x, row in selected() if row.arm == "continue"]
    needed = {i for _, _, row in tests for i in (row.first, row.second)}
    encoded = ids({inventory[i].after for i in needed})
    answers = Answers(
        offers(),
        prefixes(),
        decisions(),
        {i: encoded[inventory[i].after] for i in needed},
    )
    if answers.decisions.keys() != needed:
        raise ValueError("Different prefix inventories")
    table: defaultdict[Key, Count] = defaultdict(Count)
    for kind, x, t in tests:
        i, j = t.first, t.second
        a, b = inventory[i], inventory[j]
        responses = [(i, answers.sources(i, j)), (j, answers.sources(j, i))]
        panels = ["all"]
        if responses[0][1]["selected"] != responses[0][1]["crossed"]:
            panels.append("changed")
        if a.after != b.after:
            panels.append("different")
        if set(candidates[x][0]).intersection([*a.menu, *b.menu]):
            panels.append("named")
        if i in clean and j in clean:
            panels.append("strict")
        if a.marker and b.marker:
            panels.append("marked_text")
        for mode in ("origin", "previous"):
            for k in (1, 5):
                per_prefix = {
                    method: [
                        answers.credit(
                            n, choices[method], k, restrict=mode == "previous"
                        )
                        for n, choices in responses
                    ]
                    for method in responses[0][1]
                }
                for panel in panels:
                    for method, row in per_prefix.items():
                        table[(kind, panel, mode, method, k)].add(
                            row, per_prefix["selected"]
                        )
    print(
        "source\tpanel\tposition\tmethod\tk\theads\tprefixes\tavailable\trestricted\thits\tpct\tselected_wins\tties\tselected_losses\tselected_only\tother_only"
    )
    for key, count in sorted(table.items()):
        count.write(key)


if __name__ == "__main__":
    report()
