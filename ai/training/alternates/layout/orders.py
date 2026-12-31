"""Check whether a spelling pair recurs in exchanged roles on another page."""

from __future__ import annotations

import argparse
from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.alternates.discovery import Count
from ai.training.alternates.judge import doubles
from ai.training.alternates.layout.observe import FOLDER
from ai.training.alternates.nominate import Winner
from ai.training.alternates.references import confirmed
from ai.training.alternates.terms import registry

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.alternates.terms import Term


class Offer(NamedTuple):
    """Support in both directions with first page witnesses, or -1 if missing."""

    partner: int
    score: int
    other: int
    first: int
    second: int

    def separate(self) -> bool:
        """Ensure the exchanged order has a witness on a different training page."""
        return self.other > 0 and (
            self.first != self.second or self.score > 1 or self.other > 1
        )


type Results = tuple[dict[int, Offer], dict[int, Offer]]


def proposals() -> Results:
    """Read both complete searches for the strict layout."""
    result: Results = ({}, {})
    with (FOLDER / "opposite").open(encoding="ascii") as f:
        for line in f:
            role, u, *values = map(int, line.split())
            offer = Offer(*values)
            if u in result[role] or (offer.other == 0) != (offer.second < 0):
                raise ValueError("Invalid exchange observation")
            result[role][u] = offer
    return result


def band(total: int) -> str:
    """Compare ordered support at similar total exposure in either order."""
    if total <= 2:
        return str(total)
    if total <= 4:
        return "3-4"
    if total <= 9:
        return "5-9"
    return "10+"


def surface(x: Term, y: Term) -> Iterator[str]:
    """Keep direct comparisons of the two printed forms."""
    if x.text.islower() and y.text.islower():
        yield "lowercase"
    if doubles(x.letters).isdisjoint(doubles(y.letters)):
        yield "no_letter_pairs"
    if set(x.letters).isdisjoint(y.letters):
        yield "no_letters"


def groups(
    role: int, x: int, choices: Results, forms: list[Term], used: set[int]
) -> Iterator[str]:
    """Contrast two searches of identical events with independent reversed events."""
    offer = choices[role][x]
    y = offer.partner
    backward = choices[1 - role].get(y)
    again = choices[role].get(y)
    yield "all"
    if backward and backward.partner == x:
        yield "same_events"
        if not offer.other:
            yield "same_events_only"
    if not offer.other:
        yield "one_way"
        yield "one_way_" + band(offer.score)
    if not offer.separate():
        return
    yield "exchanged"
    yield "exchanged_" + band(offer.score + offer.other)
    if not again or again.partner != x:
        return
    if again.score != offer.other:
        raise ValueError("Inconsistent exchanged score")
    yield "both_top"
    if x >= y:
        return
    yield "distinct"
    if min(offer.score, offer.other) >= 2:
        yield "distinct_twice"
    if min(offer.score, offer.other) >= 5:
        yield "distinct_five"
    if x not in used and y not in used:
        yield "unused"
    yield from surface(forms[x], forms[y])


def run(split: str) -> None:
    """Keep the number of distinct destinations alongside directional checks."""
    labels = confirmed(split)
    forms = registry()
    choices = proposals()
    with (FOLDER / "used").open(encoding="ascii") as f:
        used = {u for line in f for u in map(int, line.split())}
    counts: dict[tuple[int, str], Count] = defaultdict(Count)
    for role, results in enumerate(choices):
        for x, p in results.items():
            choice = Winner(p.partner, p.score, 1)
            for group in groups(role, x, choices, forms, used):
                counts[(role, group)].observe(labels, x, choice)
                if (
                    group == "distinct"
                    and x in labels
                    and p.partner in labels
                    and labels[x].pages.isdisjoint(labels[p.partner].pages)
                ):
                    counts[(role, "separate_labels")].observe(labels, x, choice)
    print("role group ties issued verified same targets verified2 same2 targets2")
    for key, c in sorted(counts.items()):
        print(*key, *c.report())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    run(parser.parse_args().split)
