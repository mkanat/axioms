"""Use untouched earlier pages to check which Mass can precede the new neighbor."""

from __future__ import annotations

from array import array
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.revisions.movement.neighbor.moving import Changes

# Column zero describes the Mass immediately after a competing spelling.
# If it is the origin, the competing spelling occupies signed position -1.
OFFSETS = (1, -1, 2)
MAX = 4
MIN_OTHERS = 3
type Tally = tuple[int, int, int, int, int, int]
ZERO = (0, 0, 0, 0, 0, 0)


def collect(records: Path, changes: Changes, output: Path) -> None:
    """Count pages for each observed relation, excluding all detected crossing pages."""
    _, b = changes.label
    used: Counter[str] = Counter()
    before = changes.task.origins
    counts: dict[str, array[int]] = {}
    with records.open("rb") as f:
        for line in f:
            page, _, _, _, source, _ = line.split(b"\t")
            used["total"] += 1
            if int(page) in changes.excluded:
                used["moving"] += 1
                continue
            row = source.decode().split()
            if before.intersection(row):
                used["with_X"] += 1
                continue
            used["retained"] += 1
            seen = set()
            for i, w in enumerate(row):
                if w not in changes.label:
                    continue
                for col, delta in enumerate(OFFSETS):
                    if 0 <= i + delta < len(row):
                        position = 2 * col + int(w == b)
                        seen.add((row[i + delta].casefold(), position))
            for key, index in seen:
                if key not in counts:
                    counts[key] = array("I", ZERO)
                counts[key][index] += 1
    with output.open("w", encoding="utf-8") as out:
        for word in sorted(counts):
            print(word, *counts[word], sep="\t", file=out)
    print("exposure", dict(used), "spellings", len(counts), flush=True)


def side(a: int, b: int) -> int:
    """Let the type vote for its more witnessed earlier neighbor."""
    return int(b > a) - int(a > b)


def marks(word: str) -> str:
    """Select at most four letters from this end."""
    for i, c in enumerate(word[:MAX]):
        if not c.isalpha():
            return word[:i]
    return word[:MAX]


class Letters:
    """Each folded spelling casts at most one signed vote per position."""

    def __init__(self) -> None:
        """Keep only totals of distinct spellings."""
        self.count: defaultdict[str, list[int]] = defaultdict(lambda: [0, 0])

    def add(self, word: str, vote: int) -> None:
        """Observe successive initial Collections."""
        for j in range(1, len(marks(word)) + 1):
            self.count[word[:j]][int(vote > 0)] += 1

    def decide(self, word: str, own: int, *, width: int = MAX) -> tuple[int, int]:
        """Exclude any contribution from the exact spelling under examination."""
        for n in range(min(len(marks(word)), width), 0, -1):
            key = word[:n]
            if key not in self.count:
                continue
            a, b = self.count[key]
            a -= int(own < 0)
            b -= int(own > 0)
            if a + b >= MIN_OTHERS and a != b:
                return side(a, b), n
        return 0, 0


class Answers(NamedTuple):
    """Each prediction is the index of the chosen Mass in the competing pair."""

    common: int
    direct: int
    mirror: int
    older: int
    initial: int
    front: int
    end: int
    combined: int


class Positions:
    """Move to a new word as origin. Try spelling only after direct support ties."""

    def __init__(self, path: Path) -> None:
        """Form type votes without any future articles."""
        self.front = Letters()
        self.end = Letters()
        self.rows: dict[str, Tally] = {}
        totals = [0, 0]
        with path.open(encoding="utf-8") as f:
            for line in f:
                word, *values = line.rstrip("\n").split("\t")
                a, b, c, d, e, g = map(int, values)
                self.rows[word] = a, b, c, d, e, g
                totals[0] += a
                totals[1] += b
                vote = side(a, b)
                if vote:
                    self.front.add(word, vote)
                    self.end.add(word[::-1], vote)
        self.common = side(*totals) or -1

    def ask(self, w: str) -> Answers:
        """Choose which Mass to put before the new row origin."""
        word = w.casefold()
        a, b, c, d, e, f = self.rows.get(word, ZERO)
        own = side(a, b)
        init, _ = self.front.decide(word, own, width=1)
        first, _ = self.front.decide(word, own)
        end, _ = self.end.decide(word[::-1], own)
        votes = (
            self.common,
            own,
            side(c, d),
            side(e, f),
            init,
            first,
            end,
            own or first,
        )
        return Answers(*(int((v or self.common) > 0) for v in votes))
