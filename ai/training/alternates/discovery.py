"""Count nominations and externally corroborated destinations, preserving refusals."""

from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from ai.training.alternates.check import RECORD
from ai.training.alternates.common import DATA
from ai.training.alternates.nominate import MODES, forecasts
from ai.training.alternates.references import confirmed, targets
from ai.training.alternates.terms import registry, strict

if TYPE_CHECKING:
    from ai.training.alternates.nominate import Winner
    from ai.training.alternates.references import Identity
    from ai.training.alternates.terms import Term


def distinct(a: Term, b: Term) -> bool:
    """Exclude a shared word, including after a capitalization change."""
    return set(a.text.casefold().split()).isdisjoint(b.text.casefold().split())


def opportunities(
    forms: list[Term], labels: dict[int, Identity], level: int
) -> tuple[int, int]:
    """Count possible corroborations before and after checking sampled pages."""
    by_target = targets(labels)
    allowed = strict if level else distinct
    possible: dict[int, list[int]] = defaultdict(list)
    for u, r in labels.items():
        for v in by_target[r.target]:
            if u < v and r.separate(labels[v]) and allowed(forms[u], forms[v]):
                possible[u].append(v)
                possible[v].append(u)
    pages: dict[int, set[int]] = {}
    with (DATA / "sample").open("rb") as f:
        for u in sorted(possible):
            f.seek(64 * u * RECORD.size)
            pages[u] = {r[0] for r in RECORD.iter_unpack(f.read(64 * RECORD.size))}
            if len(pages[u]) != 64:
                raise ValueError("Incomplete sample")
    eligible = sum(
        any(pages[u].isdisjoint(pages[v]) for v in options)
        for u, options in possible.items()
    )
    return len(possible), eligible


@dataclass
class Count:
    """Each query supplies at most one nomination and each target is counted too."""

    ties: int = 0
    issued: int = 0
    verified: int = 0
    same: int = 0
    confirmed: set[int] = field(default_factory=set)
    verified_twice: int = 0
    same_twice: int = 0
    twice: set[int] = field(default_factory=set)

    def observe(self, labels: dict[int, Identity], u: int, choice: Winner) -> None:
        """Treat ties as missing proposals and uncertain destinations as unknown."""
        self.ties += choice.ties > 1
        v = choice.partner
        if v < 0:
            return
        self.issued += 1
        if u not in labels or v not in labels or not labels[u].separate(labels[v]):
            return
        x, y = labels[u], labels[v]
        self.verified += 1
        same = x.target == y.target
        if same:
            self.same += 1
            self.confirmed.add(x.target)
        if min(len(x.pages), len(y.pages)) >= 2:
            self.verified_twice += 1
            if same:
                self.same_twice += 1
                self.twice.add(x.target)

    def report(self) -> tuple[int, ...]:
        """Keep denominators with both the lighter and stricter checks."""
        return (
            self.ties,
            self.issued,
            self.verified,
            self.same,
            len(self.confirmed),
            self.verified_twice,
            self.same_twice,
            len(self.twice),
        )


def run(split: str) -> None:
    """Apply the independent link check to every nomination without filtering choices."""
    labels = confirmed(split)
    forms = registry()
    repeated = {u: r for u, r in labels.items() if len(r.pages) > 1}
    print("unanimous", len(labels), len(repeated))
    for level in (0, 1):
        valid = sum(not level or len(t.letters) >= 4 for t in forms)
        print(
            "opportunity",
            level,
            valid,
            *opportunities(forms, labels, level),
            *opportunities(forms, repeated, level),
        )
    print(
        "window level rule minimum ties issued verified same targets verified2 same2 targets2"
    )
    for mode in MODES:
        counts: dict[tuple[int, str, int], Count] = defaultdict(Count)
        n = 0
        for row in forecasts(mode):
            n += 1
            for method, selected in row.choices.items():
                for minimum in (1, 2, 7) if method in {"aligned", "loose"} else (1,):
                    if selected.score >= minimum:
                        counts[(row.level, method, minimum)].observe(
                            labels, row.unit, selected
                        )
        if n != len(forms) * 2:
            raise ValueError("Missing searches")
        for key, c in sorted(counts.items()):
            print(mode, *key, *c.report())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    run(parser.parse_args().split)
