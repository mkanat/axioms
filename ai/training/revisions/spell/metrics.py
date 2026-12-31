"""Compare the same openings under two answers, preserving article boundaries."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Iterable
    from pathlib import Path

    from ai.training.revisions.spell.spelling import Words


class Hits(NamedTuple):
    """Exact first word, first two words and complete answer through an earlier End."""

    first: bool
    two: bool
    full: bool


def hits(ref: Words, reply: Words) -> Hits:
    """Abstention misses, even at End. Every reference includes a real Mass or End."""
    return Hits(
        bool(reply) and ref[0] == reply[0],
        len(ref) >= 2 and bool(ref[1]) and ref[:2] == reply[:2],
        ref == reply,
    )


@dataclass
class Record:
    """Keep both directions of change and the effect of repeated questions per page."""

    first: int = 0
    two: int = 0
    six: int = 0
    full: int = 0
    changed: int = 0
    gains: int = 0
    losses: int = 0
    six_up: int = 0
    six_down: int = 0
    net: Counter[int] = field(default_factory=Counter)
    six_net: Counter[int] = field(default_factory=Counter)

    def update(self, page: int, a: Hits, b: Hits, *, six: bool, changed: bool) -> None:
        """Compare b against a on the same opening."""
        self.first += b.first
        self.two += b.two
        self.full += b.full
        self.changed += changed
        if six:
            self.six += b.full
            self.six_up += b.full and not a.full
            self.six_down += a.full and not b.full
            if a.full != b.full:
                self.six_net[page] += 1 if b.full else -1
        if a.first != b.first:
            self.gains += b.first
            self.losses += a.first
            self.net[page] += 1 if b.first else -1

    def fields(self) -> list[int]:
        """Show trials and article signs for the next-position contrast."""
        up = sum(x > 0 for x in self.net.values())
        down = sum(x < 0 for x in self.net.values())
        remove = self.gains - self.losses - max(0, max(self.net.values(), default=0))
        return [
            self.changed,
            self.first,
            self.two,
            self.six,
            self.full,
            self.gains,
            self.losses,
            self.six_up,
            self.six_down,
            up,
            down,
            remove,
            sum(x > 0 for x in self.six_net.values()),
            sum(x < 0 for x in self.six_net.values()),
            self.six_up - self.six_down - max(0, max(self.six_net.values(), default=0)),
        ]


@dataclass
class Group:
    """One common denominator for every comparison in this group."""

    n: int = 0
    n2: int = 0
    n6: int = 0
    prior: int = -1
    pages: int = 0
    records: dict[tuple[str, str], Record] = field(default_factory=dict)

    def add(
        self,
        page: int,
        ref: Words,
        panel: list[tuple[tuple[str, str], Hits, Hits, bool]],
    ) -> None:
        """Pages are contiguous in the shared files, even with gaps between trials."""
        self.n += 1
        self.n2 += len(ref) >= 2 and bool(ref[1])
        six = len(ref) == 6 and bool(ref[-1])
        self.n6 += six
        if self.prior != page:
            self.pages += 1
            self.prior = page
        if not self.records:
            self.records = {k: Record() for k, _, _, _ in panel}
        for k, a, b, changed in panel:
            self.records[k].update(page, a, b, six=six, changed=changed)


class Scores:
    """Compute each exact reply once per cut before adding diagnostics."""

    def __init__(self, base: str, pairs: tuple[tuple[str, str], ...] = ()) -> None:
        """Contrast all answers with the base and optionally with one another."""
        self.base = base
        self.pairs = pairs
        self.counts: dict[str, Group] = {}
        self.labels: tuple[tuple[str, str], ...] = ()

    def add(
        self, page: int, ref: Words, replies: dict[str, Words], labels: Iterable[str]
    ) -> None:
        """Add one identical panel to each requested view of the same evidence."""
        if not self.labels:
            self.labels = tuple((k, self.base) for k in replies) + self.pairs
        exact = {y: hits(ref, y) for y in set(replies.values())}
        result = {k: exact[y] for k, y in replies.items()}
        panel = [
            (
                (trial, base),
                result[base],
                result[trial],
                replies[base][:1] != replies[trial][:1],
            )
            for trial, base in self.labels
        ]
        if self.counts.get("all", None) is None or self.counts["all"].prior != page:
            self.counts.setdefault("first_page", Group()).add(page, ref, panel)
        for group in ("all", *labels):
            prior = self.counts.get(group)
            if prior is None:
                prior = self.counts[group] = Group()
            prior.add(page, ref, panel)

    def write(self, dest: Path) -> None:
        """Store full counts. Do not average over overlapping subgroups."""
        with dest.open("w", encoding="utf-8") as out:
            print(
                "group",
                "trial",
                "base",
                "n",
                "pages",
                "n2",
                "n6",
                "changed",
                "one",
                "two",
                "six",
                "full",
                "win",
                "lose",
                "win6",
                "lose6",
                "up",
                "down",
                "drop",
                "up6",
                "down6",
                "drop6",
                sep="\t",
                file=out,
            )
            for group, g in sorted(self.counts.items()):
                for key, record in g.records.items():
                    print(
                        group,
                        *key,
                        g.n,
                        g.pages,
                        g.n2,
                        g.n6,
                        *record.fields(),
                        sep="\t",
                        file=out,
                    )
