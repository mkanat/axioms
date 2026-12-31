"""Transfer a third Mass between pairs with disjoint endpoint vocabularies."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from functools import cache
from hashlib import sha256
from itertools import pairwise
from pathlib import Path
from sys import intern
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

ROOT = Path("tmp/symbols")
WORK = ROOT / "allpairs/relations"
RULES = ("direct", "joint", "product", "reverse", "separate", "breadth")
type Pair = tuple[str, str]
type Scores = tuple[float, ...]


@cache
def half(word: str) -> int:
    """Partition endpoints independently of their usage."""
    return sha256(word.encode()).digest()[0] % 2


def triples(words: list[str]) -> Iterator[tuple[str, str, str]]:
    """Keep a length-three window inside one row."""
    for a, x, b in zip(words, words[1:], words[2:], strict=False):
        if a != b and a.isalpha() and x.isalpha() and b.isalpha():
            yield a, x, b


@dataclass
class Data:
    """Preserve witnessed middle sets separately from individual positions."""

    frames: dict[Pair, set[str]] = field(default_factory=lambda: defaultdict(set))
    counts: Counter[Pair] = field(default_factory=Counter)
    after: dict[str, Counter[str]] = field(default_factory=lambda: defaultdict(Counter))
    before: dict[str, Counter[str]] = field(
        default_factory=lambda: defaultdict(Counter)
    )
    freq: Counter[str] = field(default_factory=Counter)

    def observe(self, rows: Iterable[str]) -> set[str]:
        """Accumulate training positions without consulting held-out observations."""
        middles: Counter[str] = Counter()
        for row in rows:
            words = [intern(w) for w in row.casefold().split()]
            self.freq.update(words)
            for a, b in pairwise(words):
                if a.isalpha() and b.isalpha():
                    self.after[a][b] += 1
                    self.before[b][a] += 1
            for a, x, b in triples(words):
                middles[x] += 1
                if half(a) == half(b):
                    self.frames[(a, b)].add(x)
                    self.counts[(a, b)] += 1
        return set(sorted(middles, key=lambda x: (-middles[x], x))[:128])

    def save(self, pool: set[str]) -> None:
        """Store observations outside the repository, with no inferred rows."""
        with (WORK / "frames").open("w") as out:
            for (a, b), cells in self.frames.items():
                print(a, b, self.counts[(a, b)], *sorted(cells), file=out)
        with (WORK / "neighbors").open("w") as out:
            for a, neighbors in self.after.items():
                for b, n in neighbors.items():
                    print(a, b, n, file=out)
        with (WORK / "pool").open("w") as out:
            for word in sorted(pool):
                print(word, self.freq[word], file=out)

    def load(self) -> set[str]:
        """Read frozen evidence for scoring."""
        with (WORK / "frames").open() as rows:
            for row in rows:
                a, b, n, *cells = map(intern, row.split())
                self.frames[(a, b)] = set(cells)
                self.counts[(a, b)] = int(n)
        with (WORK / "neighbors").open() as rows:
            for row in rows:
                a, b, n = map(intern, row.split())
                self.after[a][b] = self.before[b][a] = int(n)
        with (WORK / "pool").open() as rows:
            for row in rows:
                word, n = row.split()
                self.freq[word] = int(n)
        return set(self.freq)

    def candidates(self, pair: Pair, pool: set[str]) -> set[str]:
        """Use both marginal observations, reserving only novel candidates."""
        a, b = pair
        return (
            pool.intersection(self.after[a]).intersection(self.before[b])
        ) - self.frames[pair]


class Links:
    """Count positions shared by two middle Masses across distinct origins."""

    def __init__(self) -> None:
        """Begin with no origins."""
        self.total = 0
        self.support: Counter[str] = Counter()
        self.shared: Counter[Pair] = Counter()
        self.reflected: Counter[Pair] = Counter()

    def add(self, cells: set[str], backward: set[str]) -> None:
        """Record one donor frame and its observed reflection."""
        self.total += 1
        self.support.update(cells)
        for x in cells:
            for y in cells:
                self.shared[(x, y)] += 1
            for y in backward:
                self.reflected[(x, y)] += 1

    def fraction(self, x: str, y: str) -> float:
        """Return the fraction of y origins also admitting x."""
        return self.shared[(x, y)] / max(1, self.support[y])


class Transfer:
    """Compute transfer evidence using the other vocabulary half only."""

    def __init__(self, data: Data, pool: set[str], donor: int) -> None:
        """Gather joint and marginal donor observations."""
        self.joint = Links()
        self.left = Links()
        self.right = Links()
        self.data = data
        for (a, b), cells in data.frames.items():
            if half(a) == donor:
                self.joint.add(cells & pool, data.frames.get((b, a), set()) & pool)
        for source, links in ((data.after, self.left), (data.before, self.right)):
            for word, neighbors in source.items():
                if half(word) == donor:
                    links.add(pool.intersection(neighbors), set())

    def scores(self, pair: Pair, y: str) -> Scores:
        """Rank an admissible unseen middle under each treatment."""
        a, b = pair
        (x,) = self.data.frames[pair]
        direct = self.data.after[a][y] * self.data.before[b][y] / self.data.freq[y]
        joint = self.joint.fraction(x, y)
        rev = self.joint.reflected[(x, y)] / max(1, self.joint.support[y])
        separate = (self.left.fraction(x, y) + self.right.fraction(x, y)) / 2
        breadth = self.joint.support[y] / max(1, self.joint.total)
        return (
            direct,
            joint,
            direct * joint,
            direct * rev,
            direct * separate,
            direct * breadth,
        )

    def choose(self, pair: Pair, choices: set[str]) -> list[str]:
        """Break ties by direct score and then ascending spelling."""
        values = {y: self.scores(pair, y) for y in choices}
        return [
            min(values, key=lambda y, i=i: (-values[y][i], -values[y][0], y))
            for i in range(len(RULES))
        ]


def main() -> None:
    """Generate one prediction per rule for every eligible target."""
    WORK.mkdir(parents=True, exist_ok=True)
    data = Data()
    with (ROOT / "tatoeba/train.txt").open() as rows:
        pool = data.observe(rows)
    data.save(pool)
    counts: Counter[str] = Counter()
    with (WORK / "predictions").open("w") as out:
        for donor in (0, 1):
            model = Transfer(data, pool, donor)
            for pair, cells in data.frames.items():
                if half(pair[0]) == donor:
                    continue
                counts["frames"] += 1
                if len(cells) != 1 or not cells <= pool:
                    continue
                counts["one_listed_middle"] += 1
                choices = data.candidates(pair, pool)
                if choices:
                    counts["predicted"] += 1
                    counts["choices"] += len(choices)
                    counts["multiple"] += len(choices) > 1
                    print(*pair, *model.choose(pair, choices), file=out)
    print(dict(counts))


if __name__ == "__main__":
    main()
