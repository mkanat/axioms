"""Count each eligible training passage once, irrespective of its question count."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import pairwise
from typing import TYPE_CHECKING

from ai.training.inquiries.silence.rows import Rows

if TYPE_CHECKING:
    from collections.abc import Iterable

    from ai.training.inquiries.data import Prompt


def retained(exposure: Counter[str], present: Counter[str]) -> frozenset[str]:
    """Keep only words recurring in a strict majority of at least two passages."""
    return frozenset(x for x, n in exposure.items() if n >= 2 and 2 * present[x] > n)


def rotate(exposure: Counter[str], keep: frozenset[str]) -> frozenset[str]:
    """Pass retention of each spelling to its predecessor of the same frequency."""
    groups: dict[int, list[str]] = defaultdict(list)
    for x, n in sorted(exposure.items()):
        groups[n].append(x)
    return frozenset(
        x for g in groups.values() for x, y in pairwise([*g, g[0]]) if y in keep
    )


@dataclass(frozen=True, slots=True)
class Inventory:
    """Recorded mobility in the supplied answerable training examples."""

    questions: int
    passages: int
    exposure: Counter[str]
    present: Counter[str]
    eligible: Counter[str]
    shared: Counter[str]
    alternate: Counter[tuple[str, str]]
    keep: frozenset[str]
    swapped: frozenset[str]
    local: frozenset[str]

    @classmethod
    def count(cls, requests: Iterable[Prompt]) -> Inventory:
        """Pool identical passages first. Q and P supply the only observations."""
        observations: dict[str, dict[str, set[str]]] = {}
        n = 0
        for prompt in requests:
            n += 1
            rows = Rows(prompt)
            # A token never contains whitespace. No casefolded positions vanish.
            key = " ".join(rows.p)
            entries = observations.setdefault(key, {})
            for i, x in enumerate(rows.q):
                candidates = entries.setdefault(x, set())
                for k in rows.sides(i).common:
                    candidates.add(rows.p[k])
        exposure: Counter[str] = Counter()
        present: Counter[str] = Counter()
        eligible: Counter[str] = Counter()
        shared: Counter[str] = Counter()
        alternate: Counter[tuple[str, str]] = Counter()
        for p, terms in observations.items():
            present.update(terms.keys() & set(p.split()))
            exposure.update(terms.keys())
            for x, observed in terms.items():
                if observed:
                    eligible[x] += 1
                    if x in observed:
                        shared[x] += 1
                    alternate.update((x, y) for y in observed if y != x)
        keep = retained(exposure, present)
        return cls(
            n,
            len(observations),
            exposure,
            present,
            eligible,
            shared,
            alternate,
            keep,
            rotate(exposure, keep),
            retained(eligible, shared),
        )

    def summary(self) -> dict[str, int]:
        """Keep rare and widespread placements separate in the diagnostics."""
        return {
            "questions": self.questions,
            "passages": self.passages,
            "mass": len(self.exposure),
            "retained": len(self.keep),
            "shared": len(self.shared),
            "local": len(self.local),
            "local_only": len(self.local - self.keep),
            "retained_only": len(self.keep - self.local),
            "rotated_lost": len(self.keep - self.swapped),
            "rotated_gained": len(self.swapped - self.keep),
            "alternate": len(self.alternate),
            "repeated": sum(n > 1 for n in self.alternate.values()),
            "mutual": sum(
                n > 1 and self.alternate[(y, x)] > 1
                for (x, y), n in self.alternate.items()
            ),
        }
