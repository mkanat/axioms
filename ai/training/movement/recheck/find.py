"""Find occurrences with identical changes of order but different outside positions."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

from ai.training.movement.moves import ROOT, Movement, common_ending, rows, support
from ai.training.movement.recheck.read import TEMP, Edit
from ai.training.movement.run import OUT

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.movement.moves import Pair, Witnesses

BOOKS = ROOT / "pg19"
PILOT = 1_250
LATER = 14_000
CASES = TEMP / "cases.tsv"
STOPS = frozenset(".?!")
type Triple = tuple[str, str, str]
type Conditions = tuple[bool, bool]
type Change = tuple[str, str, int]


class Page(NamedTuple):
    """One whole book in the supplied training order."""

    index: int
    book: str
    size: int

    def paragraphs(self) -> Iterator[tuple[int, list[str]]]:
        """Enumerate paragraph positions from the beginning of this book."""
        with (BOOKS / "parts" / self.book).open(encoding="utf-8") as f:
            for i, line in enumerate(f):
                yield i, line.split()


def pages() -> list[Page]:
    """Set aside the pilot and keep the second comparison in different books."""
    found = []
    with (BOOKS / "books.tsv").open(encoding="utf-8") as f:
        for line in f:
            split, name, _, size, _ = line.split()
            if split == "train":
                found.append(Page(len(found), name, int(size)))
    return found


@dataclass
class Training:
    """Learn the last two letters, then record donor and stationary observations."""

    ending: str
    pivots: set[str]
    moved: set[str]
    left: dict[Pair, set[str]]
    right: dict[Pair, set[str]]
    known: set[Pair] = field(default_factory=set)
    before: Counter[Pair] = field(default_factory=Counter)
    after: Counter[Pair] = field(default_factory=Counter)
    stationary: Counter[Triple] = field(default_factory=Counter)

    def donors(self, x: str, b: str, y: str) -> set[str]:
        """Retain distinct Masses even when both flanks agree or symbols recur."""
        return self.left.get((x, b), set()) | self.right.get((b, y), set())

    def add(self, row: list[str]) -> None:
        """Record signed adjacencies including edges, and every shorter use."""
        for i, b in enumerate(row):
            if b not in self.pivots:
                continue
            if i:
                a = row[i - 1]
                self.before[(a, b)] += 1
                if a.endswith(self.ending):
                    self.known.add((a, b))
            if i + 1 < len(row):
                a = row[i + 1]
                self.after[(b, a)] += 1
                if a.endswith(self.ending):
                    self.known.add((b, a))
            if i and i + 1 < len(row):
                self.stationary[(row[i - 1], b, row[i + 1])] += 1


def training() -> Training:
    """Recover the letter ending and comparison columns from discovery only."""
    frames: Witnesses = {}
    with (OUT / "witnesses.tsv").open(encoding="utf-8") as f:
        for line in f:
            x, a, b, y = line.rstrip("\n").split("\t")
            frames.setdefault((a, b), set()).add((x, y))
    shifts = support(frames)
    counts: Counter[str] = Counter()
    for row in rows(0):
        counts.update(row)
    ending = common_ending(Movement(frames, shifts, counts).leading())
    print("Ending", ending)
    pivots: dict[str, set[str]] = defaultdict(set)
    left: dict[Pair, set[str]] = defaultdict(set)
    right: dict[Pair, set[str]] = defaultdict(set)
    for (a, b), outer in frames.items():
        if " " in a + b or not a.endswith(ending):
            continue
        pivots[b].add(a)
        for x, y in outer:
            left[(x, b)].add(a)
            right[(b, y)].add(a)
    data = Training(
        ending, {b for b, v in pivots.items() if len(v) >= 2}, set(shifts), left, right
    )
    for row in rows(0):
        data.add(row)
    print(
        len(data.pivots),
        "pivots",
        len(data.known),
        "known pairs",
        len(data.stationary),
        "shorter intervals",
        flush=True,
    )
    return data


class Case(NamedTuple):
    """Keep one proposed edit in its original sentence."""

    book: str
    paragraph: int
    start: int
    at: int
    sentence: tuple[str, ...]
    direction: int
    shorter: int
    donors: int
    before: int
    after: int
    moved: int

    def arms(self) -> Conditions:
        """Group by observing an omission and by two distinct other movers."""
        return bool(self.shorter), self.donors >= 2

    def words(self) -> tuple[str, str, str, str]:
        """Return the two flanks, mover and pivot, regardless of original order."""
        i = self.at
        x, u, v, y = (s.casefold() for s in self.sentence[i - 1 : i + 3])
        return (x, u, v, y) if self.direction > 0 else (x, v, u, y)

    def change(self) -> Change:
        """Require identical mover, pivot and original order."""
        _, a, b, _ = self.words()
        return a, b, self.direction

    def shifted(self) -> tuple[str, str, str, str]:
        """Give the four signed positions in their proposed order."""
        x, a, b, y = self.words()
        return (x, b, a, y) if self.direction > 0 else (x, a, b, y)

    def key(self) -> str:
        """Give every source occurrence a stable address with no outcome."""
        return f"{self.book}/{self.paragraph}/{self.start}/{self.at}/{self.direction}"

    def display(self) -> Edit:
        """Exchange only the two internal words, leaving both outer positions intact."""
        words = list(self.sentence)
        i = self.at
        words[i], words[i + 1] = words[i + 1], words[i]
        return Edit(self.key(), " ".join(self.sentence), " ".join(words))

    def line(self) -> str:
        """Serialize the trial without having to reread the original books."""
        return "\t".join(map(str, (*self[:4], " ".join(self.sentence), *self[5:])))

    @classmethod
    def parse(cls, line: str) -> Case:
        """Recover a single proposed change."""
        (
            book,
            row,
            start,
            at,
            sentence,
            direction,
            short,
            donors,
            before,
            after,
            moved,
        ) = line.rstrip("\n").split("\t")
        return cls(
            book,
            int(row),
            int(start),
            int(at),
            tuple(sentence.split()),
            int(direction),
            int(short),
            int(donors),
            int(before),
            int(after),
            int(moved),
        )


def candidates(
    data: Training, book: str, paragraph: int, words: list[str]
) -> Iterator[Case]:
    """Require the same form and individual edge support even in the controls."""
    tokens = [w.casefold() for w in words]
    for j, a in enumerate(tokens):
        if not a.endswith(data.ending) or not a.isalpha():
            continue
        for direction in (1, -1):
            i = j if direction == 1 else j - 1
            if i < 1 or i + 2 >= len(tokens):
                continue
            b = tokens[j + direction]
            if b not in data.pivots or b == a:
                continue
            if (tokens[i + 1], tokens[i]) in data.known:
                continue
            x, y = tokens[i - 1], tokens[i + 2]
            if (
                not x.isalpha()
                or not y.isalpha()
                or x == tokens[i + 1]
                or tokens[i] == y
            ):
                continue
            left, right = data.before[(x, b)], data.after[(b, y)]
            if not left or not right:
                continue
            short = data.stationary[(x, b, y)]
            donors = len(data.donors(x, b, y))
            if short > 1 or donors == 1:
                continue
            start = i - 1
            end = i + 3
            while start and tokens[start - 1] not in STOPS:
                start -= 1
            while end < len(words) and tokens[end] not in STOPS:
                end += 1
            if end == len(words) or not 6 <= end - start + 1 <= 36:
                continue
            yield Case(
                book,
                paragraph,
                start,
                i - start,
                tuple(words[start : end + 1]),
                direction,
                short,
                donors,
                left,
                right,
                int(a in data.moved),
            )


def scan(data: Training, books: Iterable[Page]) -> None:
    """Gather candidate edits without consulting the later books or any grades."""
    TEMP.mkdir(parents=True, exist_ok=True)
    eligible: Counter[Conditions] = Counter()
    size = 0
    with CASES.open("w", encoding="utf-8") as f:
        for k, page in enumerate(books, 1):
            size += page.size
            if k % 1000 == 0:
                print(k, size, eligible, flush=True)
            with (BOOKS / "parts" / page.book).open(encoding="utf-8") as src:
                for number, line in enumerate(src):
                    if data.ending + " " not in line.casefold():
                        continue
                    for item in candidates(data, page.book, number, line.split()):
                        f.write(item.line() + "\n")
                        eligible[item.arms()] += 1
    print(size, eligible)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    scan(training(), pages()[PILOT:LATER])
