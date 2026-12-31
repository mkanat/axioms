"""Re-enumerate page sets and alternatives on a spread of physical observations."""

from __future__ import annotations

import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
from struct import Struct
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT
from ai.training.prose.opening.ledger import Text, mapped, numbers
from ai.training.prose.opening.reference.assess import NAMES, observations, roles
from ai.training.prose.opening.reference.events import WORK
from ai.training.prose.opening.reference.questions import LIMIT
from ai.training.prose.opening.reference.run import VIEWS

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.opening.reference.assess import Answers
    from ai.training.prose.opening.reference.questions import Three, Use

CELL = Struct("<Q4I")


class Observed(NamedTuple):
    """A set of different candidate Masses and its degree of support."""

    count: int
    choices: set[int]


def indices(n: int, size: int) -> set[int]:
    """Sample uniformly by record count, visiting small files exhaustively."""
    return {i * n // size for i in range(size)} if n > size else set(range(n))


def similarity(a: set[int], c: set[int]) -> Fraction:
    """Direct fraction of possible alternative Masses that agree."""
    return Fraction(len(a & c), len(a | c) or 1)


class Check:
    """Build the relation directly by reading each selected spelling's positions."""

    def __init__(self, root: Path, folder: Path, split: str) -> None:
        """Map the original corpus, its index and the question tables."""
        self.folder = folder
        base = root / "links" / "index"
        self.text = Text(base)
        self.pages = numbers(root / "prose" / "train" / "pages")
        self.alpha = (root / "prose" / "train" / "letters").read_bytes()
        self.counts = numbers(base / "counts")
        self.positions = numbers(base / "positions")
        self.dev = Text(root / "prose" / split)
        self.ids = numbers(folder / "alternatives")
        self.cells: dict[tuple[int, int], tuple[int, int, int]] = {
            (key // 16, key % 16 - 6): (offset, high, n)
            for offset, key, high, n, _ in CELL.iter_unpack(mapped(folder / "columns"))
        }

    def allowed(self, z: int) -> bool:
        """Handle unknown, punctuation and frequent spelling exclusions."""
        return (
            z < len(self.alpha)
            and bool(self.alpha[z])
            and self.counts[z + 1] - self.counts[z] < LIMIT
        )

    def verify(self, size: int = 96) -> tuple[int, int]:
        """Check all alternatives and the three-page threshold for selected columns."""
        chosen = indices(len(self.cells), size)
        seen = 0
        for i, ((u, h), (offset, high, n)) in enumerate(self.cells.items()):
            if i not in chosen:
                continue
            pages: dict[int, set[int]] = defaultdict(set)
            for pos in self.positions[self.counts[u] : self.counts[u + 1]]:
                r = bisect_right(self.text.starts, pos) - 1
                z = pos - h
                seen += 1
                if self.text.starts[r] <= z < self.text.starts[r + 1] - 1:
                    mass = self.text.text[z]
                    if self.allowed(mass):
                        pages[mass].add(self.pages[r])
            all_z = set(self.ids[offset : offset + n])
            high_z = set(self.ids[offset : offset + high])
            if (
                len(all_z) != n
                or len(high_z) != high
                or all_z != set(pages)
                or high_z != {z for z, p in pages.items() if len(p) >= 3}
            ):
                raise ValueError(("Column mismatch", u, h))
        return len(chosen), seen

    def direct(self, use: Use, view: str, mode: str) -> Observed:
        """Generate the actual set of best-supported alternative origins."""
        row = self.dev.row(use.row)
        center = row[use.at]
        tally: Counter[int] = Counter()
        end = min(use.at + 7, len(row)) if view == "both" else use.at
        for pos in range(max(0, use.at - 6), end):
            cue = row[pos]
            if cue == center or not self.allowed(cue):
                continue
            d = pos - use.at
            if mode == "far" and abs(d) == 1:
                continue
            where = -d if mode == "reversed" else d
            offset, high, n = self.cells[(cue, where)]
            extent = n if mode == "once" else high
            tally.update(self.ids[offset : offset + extent])
        tally.pop(center, None)
        best = max(tally.values(), default=0)
        return Observed(best, {z for z, n in tally.items() if n == best})

    def compare(self, view: str, t: Three, d: Answers) -> None:
        """Check each support, intersection, first displayed shared candidate and choice."""
        decisions = roles(d)
        for mode in NAMES:
            a, b, c = (self.direct(u, view, mode) for u in t)
            for side, obs in zip(("a", "b", "c"), (a, b, c), strict=True):
                if d[f"{mode}_n_{side}"] != obs.count or d[f"{mode}_{side}"] != len(
                    obs.choices
                ):
                    raise ValueError(("Candidate mismatch", mode, t, side))
            for side, obs in (("a", a), ("b", b)):
                shared = obs.choices & c.choices
                z = d[f"{mode}_z_{side}c"]
                if len(shared) != d[f"{mode}_{side}c"] or z not in (shared or {0}):
                    raise ValueError(("Intersection mismatch", mode, t, side))
            x = similarity(a.choices, c.choices)
            y = similarity(b.choices, c.choices)
            if decisions[mode] != (y > x) - (x > y):
                raise ValueError(("Decision mismatch", mode, t))

    def sample(self, view: str, size: int = 64) -> int:
        """Reconstruct a deterministic spread of decisions across one view."""
        with (self.folder / f"{view}.answers").open(encoding="ascii") as answers:
            n = sum(1 for _ in answers) - 1
        selected = indices(n, size)
        for i, (t, d, _) in enumerate(observations(self.folder, view)):
            if i in selected:
                self.compare(view, t, d)
        return len(selected)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    args = parser.parse_args()
    check = Check(ROOT, WORK / args.split, args.split)
    print("columns_and_positions", *check.verify())
    for name in VIEWS:
        print(name, check.sample(name))
