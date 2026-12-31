"""Construct two sentences after a paragraph opening by moving Collections."""

from __future__ import annotations

import argparse
from array import array
from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.evaluate import longest
from ai.training.completion.index import ROOT, Index

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence
    from pathlib import Path
    from typing import Self

type Words = tuple[int, ...]
type Sites = dict[Words, list[int]]
type Rank = tuple[int | float, ...]
MINIMUM = 2_000
DISTINCTIVE = 1_500_000
LIMIT = 120_000


def occurrences(table: Index, part: Words) -> Iterator[int]:
    """Locate every exact appearance in a training row, ignoring boundaries of use."""
    target = array("I", part)
    delta, hits = min(
        ((j, table.witnesses(part[j - 2 : j + 1], 3)) for j in range(2, len(part))),
        key=lambda pair: len(pair[1]),
    )
    for pos in hits:
        start = pos - delta
        if start >= 0 and table.text[start : start + len(part)] == target:
            yield start


def sample(positions: Sequence[int], cap: int) -> Sequence[int]:
    """Take a deterministic stride over the observed positions of an origin."""
    return positions[:: max(1, (len(positions) + cap - 1) // cap)]


def fit(a: Words, b: Words) -> int:
    """Give one vote to an equal start and one to any equal interior column."""
    return int(a[0] == b[0]) + any(
        x == y for x, y in zip(a[1:-1], b[1:-1], strict=False)
    )


class Piece(NamedTuple):
    """Keep a comma position and, when required, a separate complete use."""

    words: Words
    site: int
    separate: int
    strength: int
    theme: float


class Sentence(NamedTuple):
    """Two Pieces or an intact sentence identified by its start position."""

    words: Words
    sites: Words
    separate: Words


@dataclass
class Window:
    """Positions after one Mass in the same paragraph."""

    x: int
    support: Counter[int]
    left: Sites
    right: Sites


@dataclass
class Frame:
    """Keep the visible positions and constraints for a new sentence."""

    prior: Words
    blocked: set[int]
    used_books: set[int]
    mobile: bool
    align_first: bool | None = None

    def alignment_priority(self, *, named: bool) -> bool:
        """Ordinarily use the alignment ranking on a side naming its origin."""
        return named if self.align_first is None else self.align_first


@dataclass
class Attempt:
    """Keep partial results when the second sentence fails."""

    x: int
    y: int
    first: Sentence | None
    second: Sentence | None = None


class Writer:
    """Case-folded training rows, including the original book boundaries."""

    def __init__(self, table: Index, book_starts: list[int]) -> None:
        """Infer a common Collection at the comma without supplying a word."""
        self.table = table
        self.starts = book_starts
        self.period = table.ids["."]
        self.comma = table.ids[","]
        after = Counter(
            table.text[p + 1]
            for p in sample(table.witnesses([self.comma], 1), 100_000)
            if table.words[table.text[p + 1]].isalpha()
        )
        self.link = after.most_common(1)[0][0]
        self.ends: dict[int, bool] = {}

    @classmethod
    def open(cls, source: Path = ROOT / "pg19") -> Self:
        """Read the existing PG-19 index and the first position of each book."""
        table = Index(source / "index")
        starts: list[int] = []
        row = 0
        with (source / "books.tsv").open(encoding="utf-8") as books:
            for raw in books:
                split, _, n, *_ = raw.split()
                if split == "train":
                    starts.append(table.starts[row])
                    row += int(n)
        if row + 1 != len(table.starts):
            raise ValueError("Book rows disagree with the position index")
        return cls(table, starts)

    def book(self, pos: int) -> int:
        """Find a book in training order."""
        return bisect_right(self.starts, pos) - 1

    def display(self, words: Words) -> str:
        """Display the space-separated Masses of one complete sentence."""
        return " ".join(self.table.words[x] for x in words) + " ."

    def distinctive(self, words: Words) -> set[int]:
        """Set aside less frequent words outside the recurring comma Collection."""
        return {
            x
            for x in words
            if x > 0
            and x != self.link
            and self.table.frequency(x) <= DISTINCTIVE
            and self.table.words[x].isalpha()
        }

    def origins(self, prompt: Words) -> list[int]:
        """Try the three least frequent known alphabetic Masses in prompt order."""
        table = self.table
        known = {v for v in prompt if v > 0 and table.words[v].isalpha()}
        rare = sorted(known, key=lambda v: (table.frequency(v), v))[:3]
        return [
            v
            for v in dict.fromkeys(prompt)
            if v in rare and MINIMUM <= table.frequency(v) <= DISTINCTIVE
        ]

    def context(self, x: int) -> Window:
        """Record the first sampled occurrence per row and its following columns."""
        table = self.table
        t = table.text
        left: Sites = defaultdict(list)
        right: Sites = defaultdict(list)
        support: Counter[int] = Counter()
        seen: set[int] = set()
        for pos in sample(table.witnesses([x], 1), LIMIT):
            row = table.row(pos)
            if row in seen:
                continue
            seen.add(row)
            start, end = table.starts[row : row + 2]
            stop = min(end - 1, pos + 41)
            support.update(set(t[pos + 1 : stop]))
            for site in range(pos + 1, stop - 1):
                if t[site] != self.comma or t[site + 1] != self.link:
                    continue
                a = site - 1
                while a >= start and site - a <= 9 and table.words[t[a]].isalpha():
                    a -= 1
                if t[a] in {0, self.period} and 4 <= site - a - 1 <= 8:
                    left[tuple(t[a + 1 : site])].append(site)
                b = site + 2
                while b < end and b - site <= 10 and table.words[t[b]].isalpha():
                    b += 1
                if t[b] == self.period and 4 <= b - site - 2 <= 8:
                    right[tuple(t[site + 2 : b])].append(site)
        return Window(x, support, left, right)

    def separate(self, words: Words, site: int) -> Words:
        """Find complete period-bounded occurrences in up to four other books."""
        found: dict[int, int] = {}
        source = self.book(site)
        for start in occurrences(self.table, (self.period, *words, self.period)):
            book = self.book(start)
            if book != source:
                found.setdefault(book, start + 1)
                if len(found) == 4:
                    break
        return tuple(found.values())

    def end_ok(self, word: int) -> bool:
        """Exclude forms whose periods very seldom close a paragraph."""
        if word not in self.ends:
            hits = sample(self.table.witnesses((word, self.period), 2), 256)
            self.ends[word] = bool(hits) and 20 * sum(
                self.table.text[p + 1] == 0 for p in hits
            ) >= len(hits)
        return self.ends[word]

    def related(self, window: Window, v: int) -> float:
        """Rank recurring joint positions, setting aside a single occurrence."""
        freq = self.table.frequency
        if v == window.x or not MINIMUM <= freq(v) <= DISTINCTIVE:
            return 0.0
        return max(0, window.support[v] - 1) / (freq(window.x) + freq(v))

    def pieces(
        self,
        window: Window,
        rows: Sites,
        frame: Frame,
        *,
        named: bool,
    ) -> list[Piece]:
        """Select possible Collections, optionally checking for another position."""
        freq = self.table.frequency
        alignment = frame.alignment_priority(named=named)
        blocked = frame.blocked - {window.x} if named else frame.blocked | {window.x}
        pool: list[tuple[Rank, Words, float]] = []
        for words, sites in rows.items():
            if (
                (named and window.x not in words)
                or not blocked.isdisjoint(words)
                or len(set(words)) != len(words)
                or min(map(freq, words)) < MINIMUM
            ):
                continue
            theme = max(self.related(window, v) for v in words)
            rank: Rank = (
                (fit(words, frame.prior), len(sites))
                if alignment
                else (theme, len(sites), fit(words, frame.prior))
            )
            pool.append((rank, words, theme))
        result: list[Piece] = []
        for _, words, theme in sorted(pool, reverse=True):
            pos = next(
                (p for p in rows[words] if self.book(p) not in frame.used_books), -1
            )
            if pos < 0 or not self.end_ok(words[-1]):
                continue
            other = self.separate(words, pos) if frame.mobile else ()
            if frame.mobile and not other:
                continue
            result.append(
                Piece(words, pos, other[0] if other else -1, len(other), theme)
            )
            if len(result) == (32 if alignment else 60):
                break
        return result

    def join(
        self,
        window: Window,
        frame: Frame,
        *,
        named: bool,
        priority: str = "books",
    ) -> Sentence | None:
        """Superimpose two comma Collections and test reuse with and without it."""
        left = self.pieces(window, window.left, frame, named=named)
        if not left:
            return None
        # The ranking intervention affects only the first side and the join.
        right = self.pieces(
            window,
            window.right,
            replace(frame, align_first=False),
            named=False,
        )

        def rank(a: Piece, b: Piece) -> Rank:
            common = fit(a.words, b.words)
            lead = fit(a.words, frame.prior)
            independent = min(a.strength, b.strength)
            if frame.alignment_priority(named=named):
                return common, lead, independent, b.theme
            links = min(a.theme, b.theme), max(a.theme, b.theme)
            if priority == "topic":
                return common, *links, independent, lead
            if priority == "front":
                return *links, common, independent, lead
            if priority == "books":
                return common, independent, *links, lead
            raise ValueError(f"Unknown priority {priority}")

        pairs = []
        for a in left:
            distinctive = self.distinctive(a.words)
            for b in right:
                if self.book(a.site) == self.book(b.site) or not distinctive.isdisjoint(
                    b.words
                ):
                    continue
                pairs.append((rank(a, b), -a.site, -b.site, a, b))
        for _, _, _, a, b in sorted(pairs, reverse=True):
            words = (*a.words, self.comma, self.link, *b.words)
            plain = (*a.words, self.link, *b.words)
            if all(
                4 * longest(self.table, list(z)) <= 3 * len(z) for z in (words, plain)
            ):
                return Sentence(words, (a.site, b.site), (a.separate, b.separate))
        return None

    def copy(self, prompt: Words, x: int) -> Attempt:
        """Use the same origin to select two intact neighboring sentences."""
        table = self.table
        t = table.text
        blocked = self.distinctive(prompt)
        result = Attempt(x, 0, None)
        best: Rank = ()
        for pos in sample(table.witnesses([x], 1), LIMIT):
            a = pos
            while pos - a <= 18 and t[a] and t[a] != self.period:
                a -= 1
            if pos - a > 18:
                continue
            k = pos + 1
            while k - a <= 19 and t[k] and t[k] != self.period:
                k += 1
            if not 10 <= k - a <= 19 or t[k] != self.period:
                continue
            b = k + 1
            while b - k <= 19 and t[b] and t[b] != self.period:
                b += 1
            if not 10 <= b - k <= 19 or t[b] != self.period:
                continue
            u, v = tuple(t[a + 1 : k]), tuple(t[k + 1 : b])
            if not blocked.isdisjoint(v) or any(
                not 9 <= len(z) - z.count(self.comma) <= 17
                or any(s != self.comma and not table.words[s].isalpha() for s in z)
                for z in (u, v)
            ):
                continue
            rank = (fit(prompt, u), len(set(prompt).intersection(u)), -pos)
            if rank > best:
                best = rank
                result = Attempt(
                    x, 0, Sentence(u, (a + 1,), ()), Sentence(v, (k + 1,), ())
                )
        return result

    def continue_from(self, prompt: Words) -> Iterator[tuple[str, Attempt]]:
        """Change the origin only after completing the first new sentence."""
        for x in self.origins(prompt):
            initial = self.context(x)
            first = self.join(
                initial, Frame(prompt, set(), set(), mobile=True), named=True
            )
            if first:
                break
        else:
            return

        def second(
            context: Window, start: Sentence, *, named: bool, mobile: bool
        ) -> Sentence | None:
            frame = Frame(
                start.words[start.words.index(self.comma) + 2 :],
                self.distinctive(prompt + start.words),
                {self.book(s) for s in start.sites},
                mobile=mobile,
            )
            return self.join(context, frame, named=named)

        tail = first.words[first.words.index(self.comma) + 2 :]
        fresh = [
            v
            for v in tail
            if v not in prompt and MINIMUM <= self.table.frequency(v) <= DISTINCTIVE
        ]
        y = max(fresh, key=lambda v: self.related(initial, v), default=0)
        yield (
            "hold",
            Attempt(x, y, first, second(initial, first, named=False, mobile=True)),
        )
        if y:
            shifted = self.context(y)
            yield (
                "move",
                Attempt(x, y, first, second(shifted, first, named=False, mobile=True)),
            )
            yield (
                "repeat",
                Attempt(x, y, first, second(shifted, first, named=True, mobile=True)),
            )
        else:
            for rule in ("move", "repeat"):
                yield rule, Attempt(x, 0, first)
        loose = self.join(
            initial, Frame(prompt, set(), set(), mobile=False), named=True
        )
        yield (
            "position",
            Attempt(
                x,
                0,
                loose,
                second(initial, loose, named=False, mobile=False) if loose else None,
            ),
        )
        yield "copy", self.copy(prompt, x)


def main() -> None:
    """Continue one complete sentence and print its witnesses."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prompt")
    args = parser.parse_args()
    writer = Writer.open()
    table = writer.table
    words = tuple(table.encode(args.prompt.rstrip(". ").split()))
    trials = dict(writer.continue_from(words))
    if not trials:
        print("[no supported first sentence]")
    for rule, attempt in trials.items():
        print(rule, table.words[attempt.x], table.words[attempt.y])
        for sentence in (attempt.first, attempt.second):
            if sentence is None:
                print("  [no construction]")
                break
            print(
                " ", writer.display(sentence.words), sentence.sites, sentence.separate
            )


if __name__ == "__main__":
    main()
