"""Find the first variable interval in an abstract using positions alone."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from heapq import nlargest
from itertools import islice
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT, Index
from ai.training.corpus.encyclopedia import tokenize

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator, Sequence

SOURCE = ROOT / "structured"
OUT = ROOT / "boundaries"
LIMIT = 16
STRIDE = 16


class Span(NamedTuple):
    """Zero-based half-open interval. An empty interval means abstain."""

    start: int
    end: int

    def text(self, words: Sequence[str]) -> str:
        """Preserve original case and punctuation."""
        return " ".join(words[self.start : self.end])


EMPTY = Span(0, 0)


def sample(index: Index, offset: int = 0) -> Iterator[list[str]]:
    """Draw a systematic sample across the source, keeping rows intact."""
    for i in range(offset, len(index.starts) - 1, STRIDE):
        start, stop = index.starts[i : i + 2]
        yield [index.words[w] for w in index.text[start : stop - 1]]


@dataclass
class Positions:
    """The observed neighbors of each pivot in selected columns from Start."""

    first: Counter[str]
    last: Counter[str]
    counts: Counter[str]
    left: dict[str, set[str]]
    right: dict[str, set[str]]

    @classmethod
    def observe(cls, rows: Iterable[Sequence[str]], shift: int = 0) -> Positions:
        """Record Start+2 through Start+4 and the Mass on either side."""
        table = cls(Counter(), Counter(), Counter(), defaultdict(set), defaultdict(set))
        for row in rows:
            table.first[row[0]] += 1
            table.last[row[-1]] += 1
            for i in range(1 + shift, min(4 + shift, len(row))):
                pivot = row[i]
                table.counts[pivot] += 1
                table.left[pivot].add(row[i - 1])
                table.right[pivot].add(row[i + 1] if i + 1 < len(row) else "")
        return table

    def difference(self, word: str) -> int:
        """Measure the excess of variety on the left."""
        return len(self.left[word]) - len(self.right[word])

    def ranked(self, n: int, *, reverse: bool = False) -> list[str]:
        """Choose n pivots. First occurrence resolves ties."""
        sign = -1 if reverse else 1
        return nlargest(n, self.counts, key=lambda w: sign * self.difference(w))

    def show(self) -> None:
        """Print the evidence behind the choices on both ends."""
        print(
            self.first.total(),
            "rows",
            self.first.most_common(3),
            self.last.most_common(3),
        )
        for w in self.ranked(8):
            print(
                w,
                self.counts[w],
                len(self.left[w]),
                len(self.right[w]),
                self.difference(w),
            )


@dataclass(frozen=True)
class Boundary:
    """Skip the modal opener and take the interval before a discovered pivot."""

    opener: str
    markers: frozenset[str]

    @classmethod
    def from_table(cls, table: Positions, n: int = 4) -> Boundary:
        """Use the same width search for all training samples."""
        return cls(table.first.most_common(1)[0][0], frozenset(table.ranked(n)))

    def begin(self, words: Sequence[str]) -> int:
        """Keep the first Mass if the prefix consists of that alone."""
        return int(len(words) > 1 and words[0] == self.opener)

    def find(self, words: Sequence[str]) -> Span:
        """Take the first qualifying break, or abstain."""
        start = self.begin(words)
        for i in range(start + 1, min(len(words), start + LIMIT + 1)):
            if words[i] in self.markers:
                return Span(start, i)
        return EMPTY


def capitals(words: Sequence[str], start: int) -> Span:
    """Take one Mass, then continue while the next starts in upper case."""
    end = start + 1
    while end < min(start + LIMIT, len(words)) and words[end][0].isupper():
        end += 1
    return Span(start, end)


def controls(index: Index, table: Positions) -> dict[str, Boundary]:
    """Change the origin, the columns, the comparison or the observations."""
    primary = Boundary.from_table(table)
    interior = Positions.observe(sample(index), 9)
    second = Counter(row[1] for row in sample(index) if len(row) > 1)
    left = nlargest(8, table.left, key=lambda w: len(table.left[w]))
    print("Start+2", second.most_common(8))
    rules = {
        "edge": primary,
        "untrimmed": Boundary("", primary.markers),
        "one": Boundary.from_table(table, 1),
        "eight": Boundary.from_table(table, 8),
        "second": Boundary(
            primary.opener, frozenset(w for w, _ in second.most_common(4))
        ),
        "second8": Boundary(
            primary.opener, frozenset(w for w, _ in second.most_common(8))
        ),
        "left": Boundary(primary.opener, frozenset(left[:4])),
        "left8": Boundary(primary.opener, frozenset(left)),
        "frequent": Boundary(
            primary.opener, frozenset(w for w, _ in table.counts.most_common(4))
        ),
        "frequent8": Boundary(
            primary.opener, frozenset(w for w, _ in table.counts.most_common(8))
        ),
        "right": Boundary(primary.opener, frozenset(table.ranked(4, reverse=True))),
        "interior": Boundary(primary.opener, frozenset(interior.ranked(4))),
    }
    del interior, second
    for name, rows in [
        ("tiny", islice(sample(index), 64)),
        ("small", islice(sample(index), 1024)),
    ]:
        rules[name] = Boundary.from_table(Positions.observe(rows))
    replicate = Positions.observe(sample(index, STRIDE // 2))
    rules["replicate"] = Boundary.from_table(replicate)
    rules["replicate8"] = Boundary.from_table(replicate, 8)
    for name, rule in rules.items():
        print(name, rule.opener, sorted(rule.markers))
    return rules


def predictions(words: list[str], rules: dict[str, Boundary]) -> dict[str, Span]:
    """Compare proposed boundaries and fixed cuts on the same abstract."""
    folded = [word.casefold() for word in words]
    guesses = {name: rule.find(folded) for name, rule in rules.items()}
    start = rules["edge"].begin(folded)
    guesses["first"] = Span(0, 1)
    guesses["two"] = Span(0, min(len(words), 2))
    guesses["capital"] = capitals(words, 0)
    guesses["case"] = capitals(words, start)
    for width in range(1, 7):
        guesses[f"fixed{width}"] = Span(start, min(len(words), start + width))
    guesses["fallback"] = (
        guesses["case"] if guesses["edge"] == EMPTY else guesses["edge"]
    )
    return guesses


def main() -> None:
    """Show how the pivots were found and optionally trace one new lead."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prompt", help="Opening text of one article")
    prompt = parser.parse_args().prompt
    data = Index(SOURCE / "index")
    observations = Positions.observe(sample(data))
    observations.show()
    if prompt is None:
        controls(data, observations)
        return
    words = tokenize(prompt).split()
    if not words:
        parser.error("Empty lead")
    rules = {
        "edge": Boundary.from_table(observations),
        "eight": Boundary.from_table(observations, 8),
    }
    for name, span in predictions(words, rules).items():
        if name in {"edge", "eight", "case"}:
            print(name, span, repr(span.text(words)))


if __name__ == "__main__":
    main()
