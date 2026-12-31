"""Test an apparent expansion against other positions of the observed symbols."""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.tatoeba import DEST
from ai.training.movement_letters.cuts import Rule, units
from ai.training.movement_letters.shorter.discover import MIN_FORM, WORK, read, roles
from ai.training.questions.run import strongest

if TYPE_CHECKING:
    from ai.training.movement_letters.shorter.discover import Pair
    from ai.training.questions.panel import Words

type Table = dict[str, Counter[str]]
PROCEDURES = (
    "raw",
    "first",
    "edge",
    "pool",
    "same_a",
    "witness",
    "next",
    "matrix",
    "counts",
    "adjacent",
    "previous",
    "direct",
    "two",
    "body",
    "side",
    "opposite",
    "guard",
)


class Reading(NamedTuple):
    """A possible place where an old first unit may contain part of a mover."""

    a: str
    x: str
    end: int
    inside: bool
    rest: Words

    @classmethod
    def at(cls, row: Words, a: str, x: str) -> Reading:
        """Keep every old cut beyond AX, including any remainder of a split unit."""
        n = len(a + x)
        for i, word in enumerate(row, start=1):
            if n < len(word):
                return cls(a, x, i, inside=True, rest=(word[n:], *row[i:]))
            n -= len(word)
            if not n:
                return cls(a, x, i, inside=False, rest=row[i:])
        raise ValueError("Short input")

    @property
    def body(self) -> str:
        """The full shorter spelling."""
        return self.a + self.x

    def expand(self, head: str, *, question: bool) -> Words:
        """Place the proposed full Mass on the appropriate side of the opening."""
        if not head:
            return ()
        if question:
            return (head, self.a, *self.rest, "?")
        return (self.a, head, *self.rest, ".")


class Matrix:
    """Counts around full and shortened forms, without the original tokenization."""

    def __init__(self, pairs: list[Pair], moved: frozenset[str]) -> None:
        """Preserve AX as an observed opening and X separately as its ending."""
        self.moved = moved
        self.pool: Table = defaultdict(Counter)
        self.forms: Table = defaultdict(Counter)
        self.divisions: dict[str, tuple[str, str]] = {}
        self.first: Table = defaultdict(Counter)
        self.second: Table = defaultdict(Counter)
        self.witness: Table = defaultdict(Counter)
        self.left: Table = defaultdict(Counter)
        self.right: Table = defaultdict(Counter)
        self.held: Counter[str] = Counter()
        self.before: Counter[str] = Counter()
        self.after: Counter[str] = Counter()
        for p in pairs:
            self.pool[p.x][p.h] += 1
            self.forms[p.form][p.h] += 1
            if self.divisions.setdefault(p.form, (p.a, p.x)) != (p.a, p.x):
                raise ValueError("Ambiguous short form")
        self.starts = {
            b: parts
            for b, parts in self.divisions.items()
            if self.forms[b].total() >= MIN_FORM
        }
        self.sizes = sorted({len(b) for b in self.starts}, reverse=True)
        self.allowed: dict[str, frozenset[str]] = {}

    def observe(
        self, row: Words, openings: frozenset[str], heads: frozenset[str]
    ) -> None:
        """Read positions relative to Start, full movers and the end of a row."""
        if len(row) >= 3 and row[0] in openings and row[1] in heads:
            self.first[row[1]][row[2]] += 1
            self.second[row[1]][row[3] if len(row) > 3 else "$"] += 1
        for i, unit in enumerate(row):
            if unit not in heads:
                continue
            if i:
                self.left[unit][row[i - 1]] += 1
                self.before[row[i - 1]] += 1
            if i + 1 < len(row):
                following = row[i + 1]
                self.right[unit][following] += 1
                self.after[following] += 1
                if following in self.starts and i + 2 < len(row):
                    self.held[following] += 1

    def separate(self) -> None:
        """Keep a second reading with a majority of distinct following units."""
        for x, peers in self.pool.items():
            common = strongest(peers)
            accepted = {common}
            for h in peers:
                places = self.witness[x + " " + h]
                shared = len(places.keys() & self.witness[x + " " + common].keys())
                if 2 * shared < len(places):
                    accepted.add(h)
            self.allowed[x] = frozenset(accepted)

    def find(self, row: Words) -> Reading | None:
        """Look for the longest recurring AX with at least two letters left."""
        text = "".join(row)
        for n in self.sizes:
            if n <= len(text) - 2 and (parts := self.starts.get(text[:n])):
                return Reading.at(row, *parts)
        return None

    def candidate(self, row: Words, item: Reading, mode: str = "pool") -> bool:
        """Allow a new edge inside an inferred unit only with positional evidence."""
        if mode == "raw":
            return True
        if mode == "first":
            return item.end == 1 and not item.inside
        if item.end > 2:
            return False
        if not item.inside:
            return True
        if mode == "edge" or (item.end == 2 and len(row[0]) >= len(item.a)):
            return False
        x = item.x
        return any(self.witness[x + " " + h][item.rest[0]] for h in self.pool[x])

    def choose(self, item: Reading, mode: str) -> str:
        """Compare different position checks with taking the most common H."""
        x = item.x
        u = item.rest[0]
        v = item.rest[1] if len(item.rest) >= 2 else "$"
        counts = self.pool[x]
        if mode in {"raw", "first", "edge", "pool"}:
            return strongest(counts)
        candidates = self.allowed[x]
        if mode in {"same_a", "witness", "next"}:
            candidates = frozenset(counts)
        if mode == "direct":
            candidates &= self.moved

        def order(h: str) -> tuple[int, int, int]:
            support = int(bool(self.first[h][u]))
            if mode == "same_a":
                support = self.forms[item.body][h]
            elif mode == "witness":
                support = int(bool(self.witness[x + " " + h][u]))
            elif mode == "counts":
                support = self.first[h][u]
            elif mode == "adjacent":
                support = int(bool(self.right[h][u]))
            elif mode == "previous":
                support = int(bool(self.left[h][u]))
            second = int(bool(self.second[h][v])) if mode == "two" else 0
            return support, second, counts[h]

        return max(sorted(candidates), key=order, default="")

    def retain(self, item: Reading, mode: str) -> bool:
        """Ask if AX can stay intact while the following unit precedes a mover."""
        u = item.rest[0]
        body = self.held[item.body] >= self.forms[item.body].total()
        side = self.before[u] >= self.after[u]
        if mode == "body":
            return body
        if mode == "side":
            return side
        if mode == "opposite":
            return body and not side
        return mode == "guard" and body and side

    def answer(self, row: Words, mode: str, *, question: bool) -> Words:
        """Expand or leave the case to the existing writer."""
        item = self.find(row)
        if (
            item is None
            or not self.candidate(row, item, mode)
            or self.retain(item, mode)
        ):
            return ()
        return item.expand(self.choose(item, mode), question=question)

    def tables(self) -> dict[str, Table]:
        """Save the large counts separately from pairs and smaller inventories."""
        return {
            "first": self.first,
            "second": self.second,
            "witness": self.witness,
            "left": self.left,
            "right": self.right,
            "either": {"held": self.held, "before": self.before, "after": self.after},
        }

    def save(self) -> None:
        """Store observations with explicit keys and a reproducible order."""
        (WORK / "counts.json").write_text(
            json.dumps(self.tables(), sort_keys=True) + "\n", encoding="ascii"
        )

    @classmethod
    def load(cls) -> Matrix:
        """Restore the position counts without reading new input rows."""
        observations = cls(read(), roles().heads)
        data = json.loads((WORK / "counts.json").read_text(encoding="ascii"))
        for key, table in observations.tables().items():
            for symbol, counts in data[key].items():
                table[symbol].update(counts)
        observations.separate()
        return observations


def prepare() -> None:
    """Attach the first remaining unit of each paired form and wider positions."""
    known = roles()
    pairs = read()
    observations = Matrix(pairs, known.heads)
    heads = known.heads | {p.h for p in pairs}
    by_id: dict[str, list[Pair]] = defaultdict(list)
    for pair in pairs:
        by_id[pair.short_id].append(pair)
    nested = Rule.load("nested")
    with (DEST / "train.ids").open(encoding="ascii") as ids:
        for line, row in zip(ids, units("train"), strict=True):
            for p in by_id.get(line.strip(), ()):
                cut = Reading.at(row, p.a, p.x)
                if "".join(row) != p.form + p.tail:
                    raise ValueError("Mismatched training witness")
                observations.witness[p.x + " " + p.h][cut.rest[0]] += 1
            observations.observe(nested.apply(row), known.openings, frozenset(heads))
    observations.save()
    book = Matrix.load()
    print(len(book.starts), "recurring shortened forms")
    for x, choices in book.pool.items():
        first = strongest(choices)
        for h in sorted(choices):
            w = book.witness[x + " " + h]
            shared = len(w.keys() & book.witness[x + " " + first].keys())
            print(x, h, choices[h], len(w), shared, h in book.allowed[x])
    print(
        "Held", sorted(b for b in book.starts if book.held[b] >= book.forms[b].total())
    )


if __name__ == "__main__":
    prepare()
