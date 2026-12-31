"""Continue an opening by transferring an interior Collection from another book."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import TYPE_CHECKING, NamedTuple

from ai.training.beyond.run import Writer
from ai.training.completion.evaluate import longest
from ai.training.completion.index import ROOT
from ai.training.corpus.encyclopedia import tokenize

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

    from ai.training.completion.index import Index

type Words = tuple[int, ...]
type Key = tuple[int, int, int]
type Rank = tuple[int | float, ...]
OUT = ROOT / "interiors"
WIDTHS = (2, 3, 4)
MODES = ("fit", "near", "topic", "middle")


def sample(positions: Sequence[int], cap: int) -> Iterator[int]:
    """Spread a fixed budget over a sorted column, including both extremes."""
    if len(positions) <= cap:
        yield from positions
        return
    for j in range(cap):
        yield positions[(len(positions) - 1) * j // (cap - 1)]


class Continuation(NamedTuple):
    """An interval observed after the last Mass of the prompt, ending in a period."""

    words: Words
    at: int
    book: int
    width: int
    aligned: int

    def rank(self) -> Rank:
        """Measure agreement before the start of the answer."""
        return self.width, self.aligned, -self.at


def read(table: Index, prompt: list[int], pos: int) -> Words:
    """Require seven to eleven alphabetic words before the first period."""
    end = table.starts[table.row(pos) + 1] - 1
    for i in range(pos + 1, min(end, pos + 13)):
        x = table.text[i]
        if not table.words[x].isalpha():
            if x == table.ids["."] and i - pos >= 8:
                words = tuple(table.text[pos + 1 : i])
                if words[0] != prompt[-1] and len(set(words)) == len(words):
                    return words
            return ()
    return ()


def sources(writer: Writer, prompt: list[int], cap: int) -> list[Continuation]:
    """Select complete continuations using only the visible positions."""
    table = writer.table
    positions: dict[int, None] = {}
    for width in range(1, min(len(prompt), 3) + 1):
        positions.update(dict.fromkeys(sample(table.witnesses(prompt, width), cap)))
    answers: list[Continuation] = []
    for pos in positions:
        words = read(table, prompt, pos)
        if not words:
            continue
        left = table.starts[table.row(pos)]
        matched = [
            pos - i >= left and table.text[pos - i] == x
            for i, x in enumerate(reversed(prompt))
        ]
        consecutive = matched.index(False) if False in matched else len(prompt)
        answers.append(
            Continuation(words, pos, writer.book(pos), consecutive, sum(matched))
        )
    answers.sort(key=Continuation.rank, reverse=True)
    return answers


@dataclass
class Ends:
    """The intervals that can be changed between two fixed Masses."""

    all: list[Continuation]
    by_ends: dict[Key, list[tuple[Continuation, int]]]
    before: set[int]


def align(continuations: list[Continuation], cap: int) -> Ends:
    """Take two to four words out of a complete ending, leaving both ends fixed."""
    rows: dict[Key, list[tuple[Continuation, int]]] = defaultdict(list)
    for source in continuations[:cap]:
        words = source.words
        for k in WIDTHS:
            if k + 2 > 3 * len(words) // 4:
                continue
            for j in range(2, len(words) - k - 1):
                slot = rows[(words[j - 1], words[j + k], k)]
                if len(slot) < 8:
                    slot.append((source, j))
    return Ends(continuations, rows, {x for x, _, _ in rows})


class Around(NamedTuple):
    """One appearance of an earlier Mass and the positions near it."""

    at: int
    left: int
    right: int
    book: int


@dataclass
class Topic:
    """Counts and original evidence for a visible word in an opening."""

    cues: list[int]
    rows: list[Around]
    relative: dict[int, float]


def neighbors(writer: Writer, x: int, cap: int) -> Iterator[Around]:
    """Keep the first sampled occurrence of this cue in each paragraph."""
    table = writer.table
    seen: set[int] = set()
    for pos in sample(table.witnesses([x], 1), cap):
        row = table.row(pos)
        if row in seen:
            continue
        seen.add(row)
        start, stop = table.starts[row : row + 2]
        yield Around(
            pos, max(start, pos - 24), min(stop - 1, pos + 25), writer.book(pos)
        )


def topic(writer: Writer, prompt: list[int], cap: int) -> Topic:
    """Align a second set of rows by three distinctive origins."""
    table = writer.table
    options = {
        w
        for w in prompt
        if 64 <= table.frequency(w) <= 1_500_000 and table.words[w].isalpha()
    }
    cues = sorted(options, key=lambda v: (table.frequency(v), v))[:3]
    rows: list[Around] = []
    scores: dict[int, float] = defaultdict(float)
    for x in cues:
        subset = list(neighbors(writer, x, cap))
        rows.extend(subset)
        counts: Counter[int] = Counter()
        for r in subset:
            counts.update(set(table.text[r.left : r.right]))
        for w, count in counts.items():
            if count > 1 and w not in prompt:
                scores[w] += (count - 1) / (
                    len(subset) * (1 + table.frequency(w) / table.frequency(x))
                )
    return Topic(cues, rows, scores)


class Change(NamedTuple):
    """Put a different interior between the same flanking words."""

    source: Continuation
    start: int
    replaced: Words
    at: int
    cue: int
    before: int
    after: int
    strength: float

    def body(self) -> Words:
        """Recreate the ending without the final mark."""
        original = self.source.words
        return (
            original[: self.start]
            + self.replaced
            + original[self.start + len(self.replaced) :]
        )

    def ranks(self) -> dict[str, Rank]:
        """Vary which relationship gets first priority."""
        w = self.source.width
        a = self.source.aligned
        sides = min(self.before, self.after)
        total = self.before + self.after
        b = self.strength
        last = -abs(self.at - self.cue), -self.source.at, -self.at, -self.start
        return {
            "fit": (w, a, sides, total, b, *last),
            "near": (min(w, 2), sides, total, w, a, b, *last),
            "topic": (min(w, 2), b, sides, total, a, *last),
            "middle": (min(w, 2), sides, b, total, a, *last),
        }


def context(words: Words, j: int, k: int, row: Words, pos: int) -> tuple[int, int]:
    """Count how far the two exact matches continue on either side."""
    left = right = 1
    while left < min(j, pos) and words[j - left - 1] == row[pos - left - 1]:
        left += 1
    while (
        j + k + right < len(words)
        and pos + k + right < len(row)
        and words[j + k + right] == row[pos + k + right]
    ):
        right += 1
    return left, right


def intervals(table: Index, ends: Ends, other: Topic) -> Iterator[Change]:
    """Superimpose two occurrences of the same ordered pair of endpoints."""
    for r in other.rows:
        row = tuple(table.text[r.left : r.right])
        for i, first in enumerate(row[:-3]):
            if first not in ends.before:
                continue
            p = i + 1
            for k in WIDTHS:
                if p + k >= len(row):
                    break
                slot = ends.by_ends.get((first, row[p + k], k))
                if not slot:
                    continue
                replacement = row[p : p + k]
                if not all(table.words[x].isalpha() for x in replacement):
                    continue
                if len(set(replacement)) < k:
                    continue
                score = max(other.relative.get(x, 0) for x in replacement)
                for source, j in slot:
                    if source.book == r.book or not set(replacement).isdisjoint(
                        source.words
                    ):
                        continue
                    left, right = context(source.words, j, k, row, p)
                    if left + right + k > 3 * len(source.words) // 4:
                        continue
                    yield Change(
                        source, j, replacement, r.left + p, r.at, left, right, score
                    )


def novel(table: Index, words: Words) -> bool:
    """Allow at most three quarters of the output words as a contiguous copy."""
    n = 3 * len(words) // 4 + 1
    return all(not table.contains(words[i : i + n]) for i in range(len(words) - n + 1))


def best(
    writer: Writer, prompt: list[int], ends: Ends, other: Topic
) -> dict[str, Change]:
    """Keep a full trace of one new ending under each priority."""
    winners: dict[str, Change] = {}
    ranks: dict[str, Rank] = {}
    blocked = set(other.cues).union(prompt)
    for trial in intervals(writer.table, ends, other):
        if not blocked.isdisjoint(trial.replaced) or not set(other.cues).isdisjoint(
            trial.source.words
        ):
            continue
        scores = trial.ranks()
        better = {m: v for m, v in scores.items() if v > ranks.get(m, ())}
        if not better or not novel(writer.table, trial.body()):
            continue
        winners.update(dict.fromkeys(better, trial))
        ranks.update(better)
    return winners


def show(writer: Writer, prompt: str, cap: int) -> None:
    """Inspect the inputs, source and changes for one opening."""
    table = writer.table
    words = table.encode(tokenize(prompt).split())
    left = align(sources(writer, words, cap), 1024)
    other = topic(writer, words, cap)
    print(
        prompt,
        len(left.all),
        len(left.by_ends),
        [table.words[x] for x in other.cues],
        flush=True,
    )
    if left.all:
        print("copy", writer.display(left.all[0].words), flush=True)
    for name, item in best(writer, words, left, other).items():
        print(
            name,
            writer.display(item.body()),
            item.before,
            item.after,
            item.source.width,
            item.source.aligned,
            item.strength,
            longest(table, list(item.body())),
        )
        print(" from", writer.display(item.source.words))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prompt", nargs="+")
    parser.add_argument("--cap", type=int, default=4096)
    args = parser.parse_args()
    writer = Writer.open()
    for prompt in args.prompt:
        show(writer, prompt, args.cap)
