"""Control both the location and direction of a decision in parallel records."""

from __future__ import annotations

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
from typing import TYPE_CHECKING, NamedTuple

from ai.training.parallel.align import tokenize
from ai.training.parallel.revision.choose import decide, propose

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.parallel.align import Row


class Record(NamedTuple):
    """A subject, two proposed emblems, an independent color and a file name."""

    name: str
    old: str
    new: str
    color: str
    alias: str


CASES = (
    Record("Iris", "swans", "horses", "red", "Birch"),
    Record("Max", "bears", "cats", "black", "Alder"),
    Record("Sela", "otters", "foxes", "blue", "Elm"),
    Record("Egan", "gulls", "robins", "silver", "Oak"),
)


class Design(NamedTuple):
    """Vary six choices independently and keep both outcomes of the query."""

    alias: bool
    switch: bool
    long: bool
    order: bool
    first_changed: bool
    old_first: bool

    def prompt(
        self, *, approved: bool, reverse: bool = False
    ) -> tuple[list[Row], Row, Row]:
        """Use just the previous examples to express the outcome of the appeal."""
        rows = []
        converted = []
        for i, r in enumerate(CASES):
            # The target and extra case exchange evidence without altering the
            # overall inventory. Only the first two cases show a completed label.
            yes = (self.first_changed, not self.first_changed, approved, not approved)[
                i
            ]
            owned = r.alias if self.alias else r.name
            old = "wild " + r.old if self.long and i == 0 else r.old
            new = "young " + r.new if self.long and i in {1, 2} else r.new
            if self.old_first:
                request = f"{r.name} asked to replace {old} with {new}."
            else:
                request = f"{r.name} asked to display {new} instead of {old}."
            if self.switch:
                a, b = ("proposal", "objection") if yes else ("objection", "proposal")
                ruling = f"The {a} for {owned} defeated the {b}."
            else:
                what = "approved" if yes else "denied"
                ruling = f"The request for {owned} was {what}."
            rows.extend(
                [
                    f"{r.name} chose {old}.",
                    request,
                    f"{r.name} received {r.color} cloth.",
                    f"{r.name} filed under {r.alias}.",
                    ruling,
                ]
            )
            converted.append(new if yes != reverse else old)
        for i in (1, 0) if self.order else (0, 1):
            r = CASES[i]
            rows.append(f"{r.name} will display {converted[i]} on {r.color}.")
        target = CASES[2]
        return (
            list(map(tokenize, rows)),
            tokenize(f"{target.name} will display"),
            tokenize(f"{converted[2]} on {target.color}."),
        )


def designs() -> Iterator[Design]:
    """Enumerate all combinations of conditions."""
    for values in product((False, True), repeat=6):
        yield Design(*values)


def report(*, reverse: bool = False) -> None:
    """Measure both exact scores including ties and unique double successes."""
    counts: Counter[tuple[bool, bool, bool]] = Counter()
    pairs: dict[tuple[bool, bool, bool], Counter[str]] = defaultdict(Counter)
    total: dict[tuple[bool, bool, bool], dict[str, Fraction]] = defaultdict(
        lambda: defaultdict(Fraction)
    )
    for choice in designs():
        part = choice[:3]
        counts[part] += 1
        correct: Counter[str] = Counter()
        for status in (False, True):
            rows, query, answer = choice.prompt(approved=status, reverse=reverse)
            for name, endings in decide(propose(rows, query, {})).items():
                if answer in endings:
                    total[part][name] += Fraction(1, len(endings))
                    correct[name] += len(endings) == 1
        for name, n in correct.items():
            pairs[part][name] += n == 2
    print("Reversed demonstrations", reverse)
    for part, n in counts.items():
        print(part, n, "pairs")
        for rule in (
            "twice",
            "first",
            "direct",
            "signed",
            "bag",
            "side",
            "intact",
            "whole",
            "whole_bag",
            "whole_signed",
        ):
            print(rule, total[part][rule], pairs[part][rule])


if __name__ == "__main__":
    report()
    report(reverse=True)
