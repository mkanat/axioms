"""Use positions after a mover to separate three competing readings of AXU."""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from itertools import pairwise
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.movement_letters.cuts import Rule
from ai.training.movement_letters.motions import WORK as ROOT
from ai.training.movement_letters.shorter.discover import roles
from ai.training.movement_letters.shorter.matrix import Matrix

if TYPE_CHECKING:
    from ai.training.movement_letters.shorter.matrix import Reading
    from ai.training.questions.panel import Words

WORK = ROOT / "compete"
HERE = Path(__file__).parent
JOIN = ("mass_only", "place_only", "together", "single", "unpaired")
SPLIT = ("adjacent", "seen", "variety", "total", "both", "column", "common", "pooled")
PRIMARY = "again"
MODES = ("old", *JOIN, *SPLIT, "fixed", PRIMARY)


class Origin(NamedTuple):
    """One possible opening and the first Mass beyond the moving parts."""

    kind: str
    row: Words
    head: str
    reading: Reading | None

    @property
    def offset(self) -> int:
        """An abbreviated opening occupies one position, an ordinary pair two."""
        return 1 if self.reading else 2

    @property
    def following(self) -> str:
        """The unit whose letters are candidates for a revised boundary."""
        return self.row[self.offset]


class Change(NamedTuple):
    """A division preserving every letter with a possible proposed expansion."""

    row: Words
    reading: Reading | None = None
    head: str = ""


class Context:
    """Compare units, pairs of units and positions at the same opening."""

    def __init__(self, book: Matrix) -> None:
        """Use only the letter-based discoveries from the two previous steps."""
        self.book = book
        self.a = roles().openings
        self.h = book.moved | {h for choices in book.pool.values() for h in choices}
        self.usual = max(sorted(self.h), key=lambda h: book.first[h].total())
        self.nested = Rule.load("nested")
        self.usage: Counter[str] = Counter()
        self.pairs: Counter[str] = Counter()
        self.support: Counter[str] = Counter()
        self.distinct: Counter[str] = Counter()
        self.wide: Counter[str] = Counter()
        self.close: Counter[str] = Counter()
        self.after: Counter[str] = Counter()

    def count(self) -> None:
        """Count different openings before a unit and before each H U."""
        positions: dict[str, set[str]] = defaultdict(set)
        reach: dict[str, set[str]] = defaultdict(set)
        anywhere: dict[str, set[str]] = defaultdict(set)
        for row in self.nested.rows("train"):
            self.usage.update(row)
            if len(row) >= 2 and row[0] in self.a:
                positions[row[1]].add(row[0])
                if len(row) >= 3 and row[1] in self.h:
                    reach[row[1] + " " + row[2]].add(row[0])
                    anywhere[row[2]].add(row[0])
        for target, source in (
            (self.support, positions),
            (self.distinct, reach),
            (self.wide, anywhere),
        ):
            target.update({k: len(v) for k, v in source.items()})
        for h in self.h:
            self.close.update(self.book.first[h])
            self.after.update(self.book.second[h])
        for row in self.nested.rows("train"):
            for x, y in pairwise(row):
                if x + y in self.usage:
                    self.pairs[x + " " + y] += 1

    def tables(self) -> dict[str, Counter[str]]:
        """Retain only observations used in the comparisons."""
        return {
            "usage": self.usage,
            "pairs": self.pairs,
            "support": self.support,
            "distinct": self.distinct,
            "wide": self.wide,
            "close": self.close,
            "after": self.after,
        }

    @classmethod
    def load(cls) -> Context:
        """Read observations without exposure to held-out rows."""
        obj = cls(Matrix.load())
        tables = json.loads((WORK / "observed.json").read_text(encoding="ascii"))
        for key, values in obj.tables().items():
            values.update(tables[key])
        return obj

    def origin(self, row: Words, mark: str) -> Origin | None:
        """Take the short-form reading first, then known A H or H A."""
        if mark == "." and (p := self.book.find(row)) and self.book.candidate(row, p):
            kind = "held" if self.book.retain(p, "guard") else "short"
            return Origin(kind, (p.body, *p.rest), self.book.choose(p, "matrix"), p)
        revised = self.nested.apply(row)
        if len(revised) < 3:
            return None
        a, h = revised[:2] if mark == "." else reversed(revised[:2])
        if h not in self.h or a not in self.a:
            return None
        return Origin("ask" if mark == "." else "tell", revised, h, None)

    def join(self, p: Reading, mode: str) -> Words:
        """Test X and one or two units after AX as an independent follower of A."""
        choices = []
        u = p.rest[0]
        for i in range(1, min(len(p.rest), 1 if mode == "single" else 2) + 1):
            w = p.x + "".join(p.rest[:i])
            witnessed = self.support[w] >= 2
            frequent = self.usage[w] > self.usage[u]
            if mode == "unpaired":
                h = self.book.choose(p, "matrix")
                frequent = not self.book.witness[p.x + " " + h][u]
            if (mode == "mass_only" or witnessed) and (
                mode == "place_only" or frequent
            ):
                choices.append((self.support[w], self.usage[w], -i, w))
        if not choices:
            return ()
        _, _, i, w = max(choices)
        return (p.a, w, *p.rest[-i:])

    def permits(self, mode: str, h: str, u: str, v: str, w: str) -> bool:
        """Check the old and proposed columns at offsets one and two after H."""
        if mode == "pooled":
            return (
                self.close[v] > self.close[u]
                and self.wide[v] > self.wide[u]
                and self.after[w] > 0
            )
        k = self.usual if mode == "common" else h
        first = self.book.first[k]
        more = self.distinct[k + " " + v] > self.distinct[k + " " + u]
        larger = first[v] > first[u]
        if mode in {"adjacent", "seen", "variety", "total", "both"}:
            return {
                "adjacent": True,
                "seen": bool(first[v]),
                "variety": more,
                "total": larger,
                "both": more and larger,
            }[mode]
        return more and larger and bool(self.book.second[k][w])

    def separate(self, item: Origin, mode: str) -> Words:
        """Require separate occurrences of both pieces and their adjacency."""
        u = item.following
        choices = []
        for i in range(1, len(u)):
            v, w = u[:i], u[i:]
            count = self.pairs[v + " " + w]
            if (
                count
                and min(self.usage[v], self.usage[w]) >= self.usage[u]
                and self.permits(mode, item.head, u, v, w)
            ):
                choices.append((count, -i, v, w))
        if not choices:
            return ()
        _, _, v, w = max(choices)
        i = item.offset
        return (*item.row[:i], v, w, *item.row[i + 1 :])

    def revise(self, item: Origin, mode: str) -> Change | None:
        """Try the competing opening, then a split after the mover once."""
        if mode == "old":
            return None
        p = item.reading
        if p and mode not in SPLIT and (merged := self.join(p, mode)):
            return Change(merged)
        if item.kind == "held" or mode in JOIN:
            return None
        row = self.separate(item, mode)
        if not row:
            return None
        if not p:
            return Change(row)
        changed = p._replace(rest=row[1:])
        h = item.head if mode == "fixed" else self.book.choose(changed, "matrix")
        return Change(row, changed, h)


if __name__ == "__main__":
    WORK.mkdir(exist_ok=True)
    context = Context(Matrix.load())
    context.count()
    print("Most common H", context.usual)
    print("Observed", {k: len(v) for k, v in context.tables().items()})
    (WORK / "observed.json").write_text(
        json.dumps(context.tables(), sort_keys=True) + "\n", encoding="ascii"
    )
