"""Recount forced repetitions from individual commitments on the same requests."""

from __future__ import annotations

import csv
import math
from collections import defaultdict
from fractions import Fraction
from typing import TYPE_CHECKING

from .decisions import BASES, RULES
from .measures import Counts, compare, outcome
from .source import same

if TYPE_CHECKING:
    from pathlib import Path

    from .measures import Outcome, Panels, Reference
    from .source import Words


class Disagreements:
    """Within each G, compare changes supported by just one displacement test."""

    def __init__(self) -> None:
        """Keep both directions of disagreement separate."""
        self.sides: dict[Words, tuple[list[int], list[int]]] = {}

    def add(self, g: Words, exact: int, change: int) -> None:
        """Record a changed answer where just one of Exact and Near qualifies."""
        self.sides.setdefault(g, ([], []))[int(not exact)].append(change)

    def check(self, row: list[str]) -> None:
        """Use rational rates and check the rounded mean separately."""
        pairs = [(a, b) for a, b in self.sides.values() if a and b]
        rates = [Fraction(sum(a), len(a)) - Fraction(sum(b), len(b)) for a, b in pairs]
        values = [
            len(pairs),
            sum(x > 0 for x in rates),
            sum(x < 0 for x in rates),
            sum(sum(a) > 0 for a, _ in pairs),
            sum(sum(a) < 0 for a, _ in pairs),
        ]
        for i in (0, 1):
            values.extend(
                (
                    sum(len(p[i]) for p in pairs),
                    sum(p[i].count(1) for p in pairs),
                    sum(p[i].count(-1) for p in pairs),
                )
            )
        same(row[:3], list(map(int, row[3:-1])), values)
        if not rates:
            same(row[:3], row[-1], "NA")
        elif not math.isclose(
            float(row[-1]),
            float(100 * sum(rates) / len(rates)),
            rel_tol=1e-9,
            abs_tol=1e-10,
        ):
            raise ValueError(("Mean matched change", row))


def scopes(t: Words, r: Reference, active: set[str]) -> set[str]:
    """Classify eligibility and training evidence independently of success."""
    groups = r.groups()
    if t[5]:
        groups.add("head")
    groups.add("collision" if t[3] > 1 else "single")
    if t[4] > 1:
        groups.add("conflict")
    if "visible" in active:
        groups.add("partial")
    groups |= active & {"seen", "intact", "varied"}
    if "near" in active:
        groups.add("both" if "exact" in active else "near_only")
    elif "exact" in active:
        groups.add("exact_only")
    if "intact" not in active:
        groups.add("no_intact")
        if r.clean:
            groups.add("no_intact_clear")
        if "exact" in active:
            groups.add("other_interval")
    return groups


class Repetitions:
    """Measure all fifteen policies, writers, lengths, subsets and distances."""

    def __init__(self) -> None:
        """Keep a separate panel for each question and comparison."""
        self.results: Panels = defaultdict(Counts)
        self.matched: defaultdict[tuple[str, ...], Disagreements] = defaultdict(
            Disagreements
        )

    def count(self, t: Words, r: Reference) -> None:
        """Include every endpoint appropriate to this horizon."""
        label = str(t[1]), "overlap" if t[2] else "apart"
        start = 4 if t[1] == 5 else 0
        offers = {
            name: t[i : i + 5] for name, i in zip(RULES, range(37, 112, 5), strict=True)
        }
        primary: dict[str, Outcome] = {}
        for k in range(start, 8):
            base = t[13 + k * 3 : 16 + k * 3]
            endpoint = "next" if k >= 4 else "through"
            for name, offer in offers.items():
                proposed = offer[1:4] if offer[0] else None
                o = outcome(r, 1 if k >= 4 else 3, base, proposed, offer[4] & (1 << k))
                self.results[(*label, endpoint, BASES[k % 4], name, "all")].add(
                    r.page, o
                )
                if k == start:
                    primary[name] = o
        self.detail(label, t, r, primary)

    def detail(
        self,
        label: tuple[str, str],
        t: Words,
        r: Reference,
        primary: dict[str, Outcome],
    ) -> None:
        """Check disagreements conditional on the same G and each declared subset."""
        key = (*label, "through" if t[1] == 3 else "next", "combined")
        active = {method for method, o in primary.items() if o.supported}
        groups = scopes(t, r, active)
        for rule in ("copy", "exact", "first"):
            for group in groups:
                self.results[(*key, rule, group)].add(r.page, primary[rule])
            if rule != "first":
                self.results[(*key, rule, f"d{t[37]}")].add(r.page, primary[rule])
        if primary["copy"].changed and ("exact" in active) != ("near" in active):
            for scope in (groups & {"no_intact", "partial", "clear_plain"}) | {"all"}:
                self.matched[(*label, scope)].add(
                    t[7:13], int("exact" in active), primary["copy"].net
                )

    def check(self, folder: Path) -> dict[str, int]:
        """Compare the independent counts with both tables."""
        groups = compare(folder / "counts.tsv", 6, self.results)
        same("force groups", groups, 360 + 4 * 60 + (3 + 5 + 25 * 2) * 2)
        seen: set[tuple[str, ...]] = set()
        with (folder / "same.tsv").open(encoding="ascii") as stream:
            rows = csv.reader(stream, delimiter="\t")
            next(rows)
            for row in rows:
                key = tuple(row[:3])
                self.matched[key].check(row)
                seen.add(key)
        same("matched groups", len(seen), 16)
        same("missing matched groups", set(self.matched) - seen, set())
        return {"force": groups, "matched": len(seen)}
