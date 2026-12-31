"""Score the editorial choice and counterfactual writing decisions separately."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from typing import TextIO

    from ai.training.prose.opening.ledger import Tokens


class Label(NamedTuple):
    """Editorial answers stay outside the writing process."""

    second: int
    width_a: int
    width_b: int
    width_c: int
    shared: int

    def answer(self) -> int:
        """Give negative one for A and positive one for B."""
        return self.second * 2 - 1


type Decisions = dict[str, int]
type Replies = dict[str, tuple[int, ...]]


@dataclass
class Spread:
    """Carry paired counts across all cases on a page without retaining them."""

    last: int = -1
    difference: int = 0
    up: int = 0
    down: int = 0
    pages: int = 0

    def add(self, page: int, delta: int) -> None:
        """Update the sign of the current page's cumulative change."""
        if self.last != page:
            self.pages += 1
            self.last = page
            self.difference = 0
        self.up -= self.difference > 0
        self.down -= self.difference < 0
        self.difference += delta
        self.up += self.difference > 0
        self.down += self.difference < 0


@dataclass
class Assignment:
    """Six possibilities, tracking both destination classes and ties."""

    aa: int = 0
    ab: int = 0
    at: int = 0
    ba: int = 0
    bb: int = 0
    bt: int = 0
    spread: Spread = field(default_factory=Spread)

    def add(self, page: int, key: int, pick: int, baseline: int) -> None:
        """Credit half a point for a tie in the assignment comparison."""
        if key < 0:
            self.aa += pick < 0
            self.ab += pick > 0
            self.at += pick == 0
        else:
            self.ba += pick < 0
            self.bb += pick > 0
            self.bt += pick == 0
        self.spread.add(page, key * (pick - baseline))

    def row(self) -> tuple[int, ...]:
        """Return totals in half points and raw data for each true class."""
        credit = 2 * (self.aa + self.bb) + self.at + self.bt
        n = self.aa + self.ab + self.at + self.ba + self.bb + self.bt
        return (
            n,
            self.spread.pages,
            self.aa,
            self.ab,
            self.at,
            self.ba,
            self.bb,
            self.bt,
            credit,
            self.aa + self.at + self.bb,
            self.spread.up,
            self.spread.down,
        )


@dataclass
class Change:
    """Count exact next-token and whole continuations against a common reference."""

    first: int = 0
    through: int = 0
    six: int = 0
    changed: int = 0
    wins: int = 0
    losses: int = 0
    different: int = 0
    gains: int = 0
    drops: int = 0
    next_pages: Spread = field(default_factory=Spread)
    full_pages: Spread = field(default_factory=Spread)

    def add(self, page: int, truth: Tokens, pick: Tokens, reference: Tokens) -> None:
        """Abstentions have empty replies, even before a genuine End."""
        a = truth[:1] == pick[:1]
        b = truth[:1] == reference[:1]
        self.first += a
        self.changed += pick[:1] != reference[:1]
        self.wins += a and not b
        self.losses += b and not a
        self.next_pages.add(page, int(a) - int(b))
        hit = truth == pick
        self.through += hit
        if truth[-1] != 0:
            base = truth == reference
            self.six += hit
            self.different += pick != reference
            self.gains += hit and not base
            self.drops += base and not hit
            self.full_pages.add(page, int(hit) - int(base))

    def counts(self) -> tuple[int, ...]:
        """Display the two paired comparisons and article sensitivity."""
        return (
            self.first,
            self.six,
            self.through,
            self.changed,
            self.wins,
            self.losses,
            self.next_pages.up,
            self.next_pages.down,
            self.different,
            self.gains,
            self.drops,
            self.full_pages.up,
            self.full_pages.down,
        )


@dataclass
class Group:
    """The common literal rule is the baseline for all paired contrasts."""

    n: int = 0
    six: int = 0
    editorial: dict[str, Assignment] = field(
        default_factory=lambda: defaultdict(Assignment)
    )
    writing: dict[str, Change] = field(default_factory=lambda: defaultdict(Change))

    def assign(self, page: int, label: Label, decisions: Decisions) -> None:
        """Score role matching without predicting any hidden positions."""
        for name, pick in decisions.items():
            self.editorial[name].add(page, label.answer(), pick, decisions["run"])

    def compose(self, page: int, truth: Tokens, answers: Replies) -> None:
        """Compare all written proposals on the same windows."""
        self.n += 1
        self.six += truth[-1] != 0
        for name, reply in answers.items():
            self.writing[name].add(page, truth, reply, answers["run"])

    def report(self, panel: str, stream: TextIO, *, writing: bool) -> None:
        """Require internally consistent totals before publishing a table."""
        if writing:
            for name, score in self.writing.items():
                baseline = self.writing["run"]
                if (
                    score.first - baseline.first != score.wins - score.losses
                    or score.six - baseline.six != score.gains - score.drops
                ):
                    raise ValueError(("Unpaired change", panel, name))
                print(
                    panel,
                    name,
                    self.n,
                    self.six,
                    score.next_pages.pages,
                    *score.counts(),
                    file=stream,
                )
        else:
            for name, counts in self.editorial.items():
                print(panel, name, *counts.row(), file=stream)
