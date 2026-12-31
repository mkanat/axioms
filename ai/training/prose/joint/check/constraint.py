"""Recompute the joint vote after hiding Masses beyond the known continuous ending."""

from __future__ import annotations

import argparse
from bisect import bisect_right
from collections import defaultdict
from dataclasses import dataclass, field
from itertools import groupby
from math import fsum
from struct import Struct
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.joint.check.collect import Corpus, draw, words
from ai.training.prose.joint.check.deletion import omit, placements
from ai.training.prose.joint.check.mirror import triggered
from ai.training.prose.joint.check.orders import sample
from ai.training.prose.joint.check.replay import WIDTH, Record, ballots, offers
from ai.training.prose.joint.check.sample import Inventory

if TYPE_CHECKING:
    from ai.training.prose.joint.check.deletion import Placement
    from ai.training.prose.joint.check.orders import Query
    from ai.training.prose.joint.check.replay import Entry, Offer

ROW = Struct("<10I")


def distances(q: Query) -> tuple[int, ...]:
    """Allow the other earlier Masses to lose their identity."""
    return tuple(j for j in range(q.width + 1, len(q.prefix) + 1) if j != q.distance)


class Vote(NamedTuple):
    """A replacement choice, its ordinary supporters and its new ballot."""

    distance: int
    support: int
    y: int
    ballot: Record

    def labels(self, q: Query) -> list[str]:
        """Separate the first gap, more distant words and supporting positions."""
        if not self.distance:
            return ["together"]
        return [
            "each",
            "boundary" if self.distance == q.width + 1 else "farther",
            "before_X" if self.distance > q.distance else "after_X",
            "supported" if self.support else "unsupported",
        ]


@dataclass
class Aligned:
    """List all observations once, then weaken only those that lose an agreement."""

    q: Query
    uses: list[Offer]
    evidence: list[Placement] = field(init=False)

    def __post_init__(self) -> None:
        """Require the ordinary vote and the promised continuous width."""
        self.evidence = placements(self.uses)
        if any(p.rank % WIDTH > self.q.width for p in self.evidence):
            raise ValueError("An observed ending longer than W")
        base = omit(self.q, self.evidence, range(0))
        if base.winner != self.q.ordinary or base.y != self.q.primary:
            raise ValueError("Different primary decision")

    def hide(self, j: int) -> Vote:
        """Use zero for hiding every eligible position simultaneously."""
        hidden = frozenset([j] if j else distances(self.q))
        changed = []
        support = 0
        for place, use in zip(self.evidence, self.uses, strict=True):
            drop = len(hidden & use.matches)
            if drop:
                if (
                    place.rank == self.q.ordinary.rank
                    and int(place.mass or 0) == self.q.primary
                ):
                    support += 1
                changed.append(place._replace(rank=place.rank - WIDTH * drop))
            else:
                changed.append(place)
        new = omit(self.q, changed, range(0))
        if not new.winner.address or new.winner.rank > self.q.ordinary.rank:
            raise ValueError("Lost the last position or increased the rank")
        if not support and new.y != self.q.primary:
            raise ValueError("Removing only rivals' agreements changed the winner")
        if not j and triggered(new.winner.rank, self.q.width):
            raise ValueError("Too many matches after hiding every earlier Mass")
        return Vote(j, support, new.y, new.winner)


def verify(q: Query, result: Vote, entries: list[Entry], inventory: Inventory) -> None:
    """Check direct substitution of unseen identities against a reduced vote."""
    prefix = list(q.prefix)
    unseen = max(len(inventory.frequencies), max(prefix) + 1)
    for j in (result.distance,) if result.distance else distances(q):
        prefix[-j] = unseen + j
    if inventory.choose(tuple(prefix), q.width) != q.distance:
        raise ValueError("Hiding an earlier word changed X")
    uses = list(offers(tuple(map(str, prefix)), q.distance, entries))
    ballot = ballots(uses)[8]
    y = next(int(u.mass or 0) for u in uses if u.address == ballot.address)
    if (y, ballot) != (result.y, result.ballot):
        raise ValueError("Direct substitution changed the result")


def issue(source: Corpus) -> None:
    """Retain signed positions and the original literal fallback on all changes."""
    inventory = Inventory(source)
    queries = list(sample(source))
    check = draw(len(queries), 4, "hide")
    with (source.work / "constraint").open("wb") as out:
        for i, q in enumerate(queries):
            entries = inventory.sites(q.prefix[-q.distance])
            aligned = Aligned(
                q, list(offers(tuple(map(str, q.prefix)), q.distance, entries))
            )
            for j in (0, *distances(q)):
                vote = aligned.hide(j)
                if i in check:
                    verify(q, vote, entries, inventory)
                out.write(ROW.pack(q.n, j, vote.support, vote.y, *vote.ballot))


class Effect(NamedTuple):
    """Tally each response once under the applicable eligibility decision."""

    n: int
    pass_same: int
    pass_diff: int
    fail_same: int
    fail_diff: int
    raw_hits: int
    gated_hits: int


def compare(q: Query, votes: list[Vote], old: int, actual: int) -> Effect:
    """Tell changes of word apart from losses of permission to use the same word."""
    if not votes or old == q.primary:
        raise ValueError("Missing comparison or primary change")
    frequencies = [0] * 4
    raw = gated = 0
    for v in votes:
        passed = triggered(v.ballot.rank, q.width)
        frequencies[2 * int(not passed) + int(v.y != q.primary)] += 1
        raw += v.y == actual
        gated += (v.y if passed else old) == actual
    a, b, c, d = frequencies
    return Effect(len(votes), a, b, c, d, raw, gated)


@dataclass
class Group:
    """Combine within-opening averages without overweighting longer prefixes."""

    pages: set[int] = field(default_factory=set)
    effects: list[Effect] = field(default_factory=list)
    literal: int = 0
    ordinary: int = 0
    changed_word: int = 0
    gate_only: int = 0
    stable_raw: int = 0
    stable_gated: int = 0

    def add(
        self, page: int, q: Query, results: list[Vote], answers: tuple[int, int]
    ) -> None:
        """Defer to One when any of the position checks changes the choice."""
        old, actual = answers
        e = compare(q, results, old, actual)
        self.pages.add(page)
        self.effects.append(e)
        self.literal += old == actual
        self.ordinary += q.primary == actual
        different = e.pass_diff + e.fail_diff > 0
        self.changed_word += different
        self.gate_only += e.fail_same > 0
        self.stable_raw += (old if different else q.primary) == actual
        self.stable_gated += (q.primary if e.pass_same == e.n else old) == actual

    def report(self, label: str) -> None:
        """Show counts and the average over one hidden position per opening."""
        expected = [
            fsum(e[k] / e.n for e in self.effects)
            for k in range(1, len(Effect._fields))
        ]
        print(
            label,
            len(self.effects),
            len(self.pages),
            sum(e.n for e in self.effects),
            self.changed_word,
            self.gate_only,
            self.literal,
            self.ordinary,
            self.stable_raw,
            self.stable_gated,
            *(f"{x:.3f}" for x in expected),
        )


def report(source: Corpus) -> None:
    """Use next Masses only to evaluate recorded decisions."""
    previous = words(source.work / "original")
    pages = words(source.prose / source.split / "pages")
    data = ROW.iter_unpack((source.work / "constraint").read_bytes())
    groups: dict[str, Group] = defaultdict(Group)
    for q, (n, rows) in zip(
        sample(source), groupby(data, key=lambda row: int(row[0])), strict=True
    ):
        if q.n != n:
            raise ValueError("Different cuts")
        parts: dict[str, list[Vote]] = defaultdict(list)
        for j, row in zip((0, *distances(q)), rows, strict=True):
            if j != row[1]:
                raise ValueError("Missing distance")
            choice = Vote(j, row[2], row[3], Record(*row[4:]))
            for label in choice.labels(q):
                parts[label].append(choice)
        page = pages[bisect_right(source.first, n) - 1]
        answers = previous[n], source.opening(n)[1]
        for label, votes in parts.items():
            main = groups[label]
            if page not in main.pages:
                groups["first_" + label].add(page, q, votes, answers)
            main.add(page, q, votes, answers)
    print(
        "scope n pages votes any_raw_change any_gate_only one ordinary keep_on_raw_agreement keep_on_pass_agreement pass_same pass_diff fail_same fail_diff raw_hits gated_hits"
    )
    for label, total in groups.items():
        total.report(label)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", choices=("pilot", "dev", "test"))
    parser.add_argument("action", choices=("issue", "report"))
    args = parser.parse_args()
    (issue if args.action == "issue" else report)(Corpus(args.dataset))
