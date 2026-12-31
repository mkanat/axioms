"""Recompute every paired pilot result from the plain paragraph and article files."""

from __future__ import annotations

from collections import defaultdict
from typing import TYPE_CHECKING

from .panels import Panel, Pilot, verify
from .policies import rules
from .replay import EMPTY, GAP, METHODS, affordable, ballots

if TYPE_CHECKING:
    from .panels import Event, Groups, Opening
    from .replay import Decision


class Comparisons:
    """Generate all planned pilot comparisons at a single horizon."""

    def __init__(self, source: Pilot, h: int) -> None:
        """Keep distinct sets for first assigned and first changed cuts."""
        self.source = source
        self.h = h
        self.method = "firm" if h == 1 else "main"
        self.groups: Groups = defaultdict(Panel)
        self.assigned: set[int] = set()
        self.different: set[int] = set()

    def add(self, t: Opening, lower: int, group: tuple[Decision, ...]) -> None:
        """Evaluate whole replies only where six real author positions remain."""
        h = self.h
        if h == 6 and not t.truth[-1]:
            return
        one = self.source.choice(t.one, h)
        three = self.source.choice(t.three, h)
        self.groups[(h, "literal", "three")].add(t.compare(h, one, three))
        options = rules(group, t.one, whole=h == 6)
        for label, p in options.items():
            if p:
                event = t.compare(h, one, self.source.reply(p))
                self.groups[(h, "against_one", label)].add(event)
        site = options[self.method]
        proposed = self.source.reply(site) if site else one
        pair = t.compare(h, one, proposed)
        word = t.truth[0] in self.source.letters
        flags = {
            "clear": t.clear,
            "no_six": t.fresh,
            "new_join": t.joined,
            "word": word,
            "searched": bool(lower),
        }
        if site:
            flags.update(self.conditions(t, pair, group[3]))
            flags["issued_end"] = proposed[0] == 0
        for name, active in flags.items():
            if active:
                self.groups[(h, name, self.method)].add(pair)

    def conditions(self, t: Opening, pair: Event, main: Decision) -> dict[str, bool]:
        """Recompute position and support conditions on assigned responses."""
        first = t.page not in self.assigned
        changed = pair.changed and t.page not in self.different
        self.assigned.add(t.page)
        if pair.changed:
            self.different.add(t.page)
        extra = main.length - 1 - t.one.length
        bit = 1 if self.h == 6 else 4
        support = main.votes if self.h == 6 else main.first_votes
        return {
            "issued": True,
            "issued_clear": t.clear,
            "first_page": first,
            "first_change": changed,
            "issued_word": t.truth[0] in self.source.letters,
            "issued_six_letters": self.h == 6
            and all(w in self.source.letters for w in t.truth),
            "issued_new_join": t.joined,
            "actual_end": t.truth[0] == 0,
            "unknown_last": t.one.length == 0,
            "prior_tie": bool(t.one.flags & bit),
            "different_gaps": main.distance == 0,
            "gap_before": main.distance == t.one.length + 1,
            "gap_within": 2 <= main.distance <= t.one.length,
            "one_more": extra == 1,
            "two_more": extra == 2,
            "three_more": extra >= 3,
            "new_tie": bool(main.flags & bit),
            "single_site": main.n == 1,
            "repeated": support >= 2,
        }


def score() -> None:
    """Replay the entire pilot, including the original One and Three elections."""
    source = Pilot()
    column, whole = Comparisons(source, 1), Comparisons(source, 6)
    for t in source.openings():
        lower, _ = affordable(source, t.q, t.one.length)
        sites = source.sites(t.q, lower)
        group = (
            tuple(ballots(source, sites, t.one.length))
            if sites
            else (EMPTY,) * len(METHODS)
        )
        column.add(t, lower, group)
        whole.add(t, lower, group)
    groups = column.groups | whole.groups
    populations = {key: groups[(key[0], "literal", "three")] for key in groups}
    verify(GAP / "pilot" / "dev.simple.tsv", groups, populations)


if __name__ == "__main__":
    score()
