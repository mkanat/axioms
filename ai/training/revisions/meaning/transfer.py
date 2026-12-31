"""License new positions through a preferred direct or indirect partner."""

from __future__ import annotations

import argparse
from collections import Counter
from itertools import groupby
from operator import itemgetter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import mapped
from ai.training.revisions.meaning.assign import SAMPLE
from ai.training.revisions.meaning.check_usage import order
from ai.training.revisions.meaning.evidence import SIZES, ballots
from ai.training.revisions.meaning.exposure import Exposure
from ai.training.revisions.meaning.positions import DISTINCT, ROW
from ai.training.revisions.meaning.requests import paths

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

type Pair = tuple[int, int]


class Partner(NamedTuple):
    """A source, the most supported exchange, and fixed alternative donors."""

    x: int
    y: int
    ordinary: int
    frequent: int
    support: int
    options: int
    mutual: int


class Choice(NamedTuple):
    """Candidate support before any ordinary position requests are drawn."""

    y: int
    support: int
    signed: int
    pages: int
    mutual: int


def prefer(x: int, options: list[Choice]) -> Partner | None:
    """Require a unique leader with repeated support. Prefer that leader on other ties."""
    if not options:
        return None
    best = max(p.support for p in options)
    leaders = [o for o in options if o.support == best]
    if best < 2 or len(leaders) > 1:
        return None
    y = leaders[0].y
    ordinary = max(options, key=lambda p: (p.signed, p.support, -p.y))
    frequent = max(options, key=lambda p: (p.pages, p.support, -p.y))
    return Partner(x, y, ordinary.y, frequent.y, best, len(options), leaders[0].mutual)


def choose(folder: Path, role: str) -> Iterator[Partner]:
    """Keep full samples with at least 48 independent visits per donor."""
    stats = Exposure(folder, role)
    data = ballots(folder, role, "scores")
    for x, group in groupby(data, key=itemgetter(0)):
        if stats.pages[x] < 64 or not stats.low[x]:
            continue
        options = [
            Choice(y, v[0], v[-6], v[-7], v[6 if role == "arcs" else 7])
            for _, y, flags, v in group
            if flags & DISTINCT
            and stats.low[y]
            and v[-7] >= 64
            and (role != "arcs" or v[12])
            and stats.removed(x, y) <= 16
        ]
        item = prefer(x, options)
        if item is not None:
            yield item


def save(folder: Path) -> None:
    """Keep the preferred donors before the request and key are constructed."""
    counts: Counter[str] = Counter()
    with (folder / "partners").open("w", encoding="ascii") as out:
        for role in SIZES:
            for p in choose(folder, role):
                print(role, *p, file=out)
                counts[role] += 1
                counts[role + "_rival"] += p.ordinary != p.y
    print(dict(counts))


def read(folder: Path) -> dict[str, dict[int, Partner]]:
    """Restore preferences from the fixed training inventory."""
    result: dict[str, dict[int, Partner]] = {role: {} for role in SIZES}
    with (folder / "partners").open(encoding="ascii") as f:
        for line in f:
            role, *fields = line.split()
            row = Partner._make(map(int, fields))
            result[role][row.x] = row
    return result


class Outer:
    """Occupied signed positions at distance two, to the left and right."""

    def __init__(self) -> None:
        """Each term has a separate origin."""
        self.left: set[int] = set()
        self.right: set[int] = set()

    def collect(self, a: int, b: int) -> None:
        """Never interpret a missing position as a word."""
        if a:
            self.left.add(a)
        if b:
            self.right.add(b)

    def score(self, q: Pair) -> int:
        """Count exact signed agreement with the proposed origin."""
        return int(q[0] in self.left) + int(q[1] in self.right)

    def contains(self, word: int) -> bool:
        """Forget the sign of a given occupied column."""
        return word in self.left or word in self.right


class Ordinary(Outer):
    """Occupancy on the independent pages, including prescribed distance controls."""

    def __init__(self, rows: Iterable[tuple[int, int, int, int, int]]) -> None:
        """Keep individual columns separate from joint uses."""
        super().__init__()
        self.inner = Outer()
        self.pairs: set[Pair] = set()
        for _, l2, l1, r1, r2 in rows:
            self.collect(l2, r2)
            self.inner.collect(l1, r1)
            if l2 and r2:
                self.pairs.add((l2, r2))
        self.words = self.left | self.right

    def unsigned(self, q: Pair) -> int:
        """Keep distance and drop direction."""
        return int(q[0] in self.words) + int(q[1] in self.words)

    def anywhere(self, q: Pair) -> int:
        """Ignore both sign and distance inside the four-column sample."""
        return sum(word in self.words or self.inner.contains(word) for word in q)


class History:
    """Count ordinary and editorial evidence at separate origins."""

    def __init__(self, folder: Path) -> None:
        """Use every retained editorial row involving a proposed source."""
        self.partners = read(folder)
        self.edit = {x: Outer() for group in self.partners.values() for x in group}
        self.adjacent = {x: Outer() for x in self.edit}
        with (folder / "edits").open("rb") as f:
            while chunk := f.read(ROW.size * 65536):
                for _, x, y, l2, l1, r1, r2, _, _ in ROW.iter_unpack(chunk):
                    for term in (x, y):
                        if term in self.edit:
                            self.edit[term].collect(l2, r2)
                            self.adjacent[term].collect(l1, r1)
        self.sample = mapped(folder / "samples")
        self.offset = memoryview(mapped(folder / "ranges")).cast("I")[::2]
        self.cache: dict[Pair, Ordinary] = {}

    def get(self, x: int, source: int = 0) -> Ordinary:
        """Keep 64 visits at a source and 48 disjoint visits at a donor."""
        key = (x, source)
        if key not in self.cache:
            if len(self.cache) >= 512:
                self.cache.clear()
            a, b = self.offset[x], self.offset[x + 1]
            if b - a != 64:
                raise ValueError("Expected 64 independent visits")
            rows = list(
                SAMPLE.iter_unpack(self.sample[SAMPLE.size * a : SAMPLE.size * b])
            )
            if source:
                i, j = self.offset[source], self.offset[source + 1]
                avoid = {
                    v[0]
                    for v in SAMPLE.iter_unpack(
                        self.sample[SAMPLE.size * i : SAMPLE.size * j]
                    )
                }
                rows = [row for row in rows if row[0] not in avoid]
                if len(rows) < 48:
                    raise ValueError("Lost independent donor support")
                rows = sorted(rows, key=lambda row: order(int(row[0])))[:48]
            self.cache[key] = Ordinary(rows)
        return self.cache[key]

    def fresh(self, x: int, a: Pair, b: Pair) -> bool:
        """Require all four far positions unseen at this origin, even under a swap."""
        return all(
            not rows.score(q) for rows in (self.edit[x], self.get(x)) for q in (a, b)
        )

    def entirely_new(self, x: int, a: Pair, b: Pair) -> bool:
        """Exclude an exterior word previously at any of the four source positions."""
        own = self.get(x)
        records = own, own.inner, self.edit[x], self.adjacent[x]
        return not any(row.contains(w) for row in records for w in (*a, *b))

    def contrast(self, p: Partner, a: Pair, b: Pair) -> dict[str, int]:
        """Give both frames to a single source and evaluate which is more supported."""
        own, edit = self.get(p.x), self.edit[p.x]
        donor, other, often = (
            self.get(p.y, p.x),
            self.get(p.ordinary, p.x),
            self.get(p.frequent, p.x),
        )
        return {
            "own": own.score(a) - own.score(b),
            "own_unsigned": own.unsigned(a) - own.unsigned(b),
            "own_near": own.inner.score(a) - own.inner.score(b),
            "own_any": own.anywhere(a) - own.anywhere(b),
            "edits": edit.score(a) - edit.score(b),
            "transfer": donor.score(a) - donor.score(b),
            "same_row": int(a in donor.pairs) - int(b in donor.pairs),
            "unsigned": donor.unsigned(a) - donor.unsigned(b),
            "mirror": donor.score(a[::-1]) - donor.score(b[::-1]),
            "distance_one": donor.inner.score(a) - donor.inner.score(b),
            "ordinary": other.score(a) - other.score(b),
            "prevalent": often.score(a) - often.score(b),
        }

    def answer(self, role: str, x: int, y: int, a: Pair, b: Pair) -> dict[str, int]:
        """Return the difference of sums. Equal mass totals force a prevalence tie."""
        group = self.partners[role]
        left = self.contrast(group[x], a, b)
        right = self.contrast(group[y], b, a)
        result = {k: v + right[k] for k, v in left.items()}
        result["own_first"] = result["own"] or result["transfer"]
        for method in (
            "edits",
            "ordinary",
            "prevalent",
            "mirror",
            "unsigned",
            "distance_one",
        ):
            result["own_then_" + method] = result["own"] or result[method]
        result["change_first"] = result["transfer"] or result["own"]
        result["local"] = result["own_then_edits"] or result["own_any"]
        for method in ("transfer", "ordinary", "mirror"):
            result["local_then_" + method] = result["local"] or result[method]
            result["both_" + method] = (
                result[method] if left[method] * right[method] > 0 else 0
            )
        return result


def predict(held: Path, training: Path) -> None:
    """Receive two term IDs and four words with all identity and scoring fields removed."""
    history = History(training)
    first = True
    with (
        (held / "contexts").open(encoding="ascii") as f,
        (held / "placements").open("w", encoding="ascii") as out,
    ):
        for line in f:
            role, *fields = line.split()
            x, y, leftword, rightword, u, v = map(int, fields)
            votes = history.answer(role, x, y, (leftword, rightword), (u, v))
            if first:
                print(*votes, file=out)
                first = False
            print(*votes.values(), file=out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("save", "predict"))
    parser.add_argument("split", choices=("pilot", "dev", "test"))
    args = parser.parse_args()
    held, train = paths(args.split)
    if args.step == "save":
        save(train)
    else:
        predict(held, train)
