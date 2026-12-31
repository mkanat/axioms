"""Recount interval ballots, paired comparisons and isolated changes."""

from __future__ import annotations

from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from .decisions import GATES, LENSES
from .measures import Counts, compare, outcome
from .source import same

if TYPE_CHECKING:
    from pathlib import Path

    from .measures import Outcome, Panels, Reference
    from .source import Words


PAIRS = (
    ("same", "exact"),
    ("any", "exact"),
    ("same", "any"),
    ("same", "near"),
    ("same", "other"),
    ("aligned", "same"),
    ("aligned", "different"),
    ("aligned", "rotated"),
    ("aligned", "bag"),
    ("aligned", "edges"),
)


class Answer(NamedTuple):
    """A proposal after support checks and the accepted reply."""

    offered: Words | None
    used: int
    final: Words


class Context:
    """One disjoint decision at the requested endpoint."""

    def __init__(self, v: Words, column: int, r: Reference) -> None:
        """Decode the sealed choices and their two competing defaults."""
        self.v = v
        self.r = r
        self.column = column
        self.width = 1 if column else 3
        self.label = str(v[1]), "next" if column else "through"
        self.repeated = v[10:13]
        self.ordinary = v[13 + 3 * column : 16 + 3 * column]
        self.parent = v[19 + 3 * column : 22 + 3 * column]
        self.votes = {
            name: v[i : i + 19]
            for name, i in zip(LENSES, range(25, 215, 19), strict=True)
        }
        self.fresh = self.votes["intact"][15] == 0
        self.clean = r.clean and self.fresh

    def answer(self, lens: str, gate: int) -> Answer:
        """Distinguish activity from reaching a different final answer."""
        block = self.votes[lens]
        if not block[17] & (1 << gate):
            return Answer(None, 0, self.ordinary)
        support = block[7:10] if GATES[gate] == "sites" else block[:3]
        used = block[18] & (1 << (2 * gate + self.column))
        return Answer(support, used, support if used else self.ordinary)

    def scopes(self, name: str, a: Answer) -> set[str]:
        """Select subsets from the actual placement and ordinary decisions."""
        groups = self.r.groups()
        if self.v[3]:
            groups.add("head")
        if self.fresh:
            groups.add("no_intact")
        if self.clean:
            groups.add("no_intact_clear")
        if self.votes[name][16] > 1:
            groups.add("conflicting")
        if a.offered is not None:
            groups.add(
                "repeat_winner" if a.offered == self.repeated else "alternate_winner"
            )
            if not a.offered[self.width - 1]:
                groups.add("earlier_end")
            if a.offered not in {self.ordinary, self.parent}:
                groups.add("different_origins")
        return groups


class Intervals:
    """Compare votes to Combined and to the named competing interventions."""

    def __init__(self) -> None:
        """Store counts and a compact list of all isolated disagreement cases."""
        self.totals: Panels = defaultdict(Counts)
        self.pairs: Panels = defaultdict(Counts)
        self.isolated: Panels = defaultdict(Counts)
        self.cases: list[str] = []

    def count(self, v: Words, r: Reference) -> None:
        """Measure both horizons and use the primary one for detailed checks."""
        for column in range(int(v[1] == 5), 2):
            c = Context(v, column, r)
            for gate, tag in enumerate(GATES):
                detail = c.width == 6 - v[1] and gate <= 1
                decisions = {name: c.answer(name, gate) for name in LENSES}
                for name, a in decisions.items():
                    key = (*c.label, name, tag)
                    o = outcome(r, c.width, c.ordinary, a.offered, a.used)
                    self.totals[(*key, "all")].add(r.page, o)
                    if detail and name in {"same", "different", "aligned"}:
                        for group in c.scopes(name, a):
                            self.totals[(*key, group)].add(r.page, o)
                    if (
                        detail
                        and name == "aligned"
                        and a.final not in {c.ordinary, c.repeated}
                    ):
                        self.alone(c, gate, decisions, o)
                if detail:
                    self.contrasts(c, tag, decisions)

    def contrasts(self, c: Context, tag: str, decisions: dict[str, Answer]) -> None:
        """Check active-on-both comparisons, including unchanged active answers."""
        parent = c.v[219] & (1 << c.column)
        decisions["exact"] = Answer(c.repeated if parent else None, parent, c.parent)
        for new, old in PAIRS:
            a, b = decisions[new], decisions[old]
            o = outcome(c.r, c.width, b.final, a.final, 1)
            groups = ["all"]
            if c.r.clean:
                groups.append("clear_plain")
            if c.clean:
                groups.append("no_intact_clear")
            if a.used and b.used:
                groups.append("both_active")
                if c.r.clean:
                    groups.append("both_active_clear")
            for group in groups:
                self.pairs[(*c.label, new, tag, group, old)].add(c.r.page, o)

    def alone(
        self, c: Context, gate: int, decisions: dict[str, Answer], o: Outcome
    ) -> None:
        """Rebuild each changed nonrepetition and its clean and pivotal subsets."""
        v = c.v
        selected = decisions["aligned"].final
        opponents = {a.final for name, a in decisions.items() if name != "aligned"}
        raw = {a[:3] for name, a in c.votes.items() if name != "aligned" and a[3]}
        distinct = selected not in opponents
        unique = selected not in raw
        word = all(selected[0] != x[0] for x in opponents | {c.ordinary, c.repeated})
        pivot, other = v[215 + gate], v[217 + gate]
        groups = {
            "all": True,
            "clear_plain": c.r.clean,
            "no_intact_clear": c.clean,
            "alone": distinct,
            "alone_clear": distinct and c.clean,
            "alone_first": distinct and word,
            "alone_pivotal": distinct and pivot,
            "alone_different": distinct and other,
            "raw_alone": unique,
            "raw_alone_clear": unique and c.clean,
            "raw_pivotal_clear": unique and c.clean and pivot,
        }
        for group, ok in groups.items():
            if ok:
                self.isolated[(*c.label, "aligned", GATES[gate], group)].add(
                    c.r.page, o
                )
        lead = c.votes["aligned"]
        fields = (
            v[0],
            v[1],
            GATES[gate],
            c.r.page,
            c.r.row,
            v[2],
            int(c.r.clean),
            int(c.fresh),
            int(distinct),
            int(unique),
            int(word),
            pivot,
            other,
            lead[5],
            lead[3],
            int(o.before),
            int(o.after),
        )
        self.cases.append("\t".join(map(str, fields)))

    def check(self, folder: Path) -> dict[str, int]:
        """Compare each compact row and the individual case ledger."""
        counts = {
            "vary": compare(folder / "counts.tsv", 5, self.totals),
            "pairs": compare(folder / "contrasts.tsv", 6, self.pairs),
            "isolated": compare(folder / "interval.tsv", 5, self.isolated),
        }
        same("interval groups", counts, {"vary": 318, "pairs": 200, "isolated": 44})
        with (folder / "cases.tsv").open(encoding="ascii") as cases:
            next(cases)
            for actual, expected in zip(cases, self.cases, strict=True):
                same("individual case", actual.rstrip("\n"), expected)
        return {**counts, "cases": len(self.cases)}
