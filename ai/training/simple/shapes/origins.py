"""Ask which observed opening can follow this earlier Collection at these positions."""

from __future__ import annotations

import argparse
import struct
from collections import Counter, defaultdict
from itertools import pairwise
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.shapes.align import Move
from ai.training.simple.shapes.observe import load
from ai.training.simple.shapes.rows import SIMPLE, WORK, bodies, double, pairs

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

    from ai.training.simple.shapes.observe import Material
    from ai.training.simple.shapes.rows import Rows, Words

RADIUS = 16
MIN_PAGES = 3
POINT = struct.Struct("<II")


class Choice(NamedTuple):
    """A source interval and a witnessed destination with its first opening removed."""

    old: Words
    left: Words
    right: Words

    @classmethod
    def inspect(cls, text: Words, m: Move, end: str) -> tuple[Choice, str] | None:
        """Ask if this move introduces a replaceable Mass after a boundary."""
        i = m.insert.index(end) + 1
        if i >= len(m.insert):
            return None
        return cls(text[m.first : m.stop], m.insert[:i], m.insert[i + 1 :]), m.insert[i]

    def propose(self, m: Move, w: str) -> Move:
        """Keep the same site and all previously chosen words except this one."""
        return Move(m.first, m.stop, (*self.left, w, *self.right))


type Alternatives = dict[Choice, dict[str, int]]


def discover(data: Material) -> Alternatives:
    """Keep competing Masses at the same position on at least three pages apiece."""
    observations: dict[Choice, dict[str, set[int]]] = defaultdict(
        lambda: defaultdict[(str, set[int])](set)
    )
    for row in data.rows:
        m = row.alignment.exchange(row.one, row.two, split=True)
        opening = Choice.inspect(row.one, m, data.end)
        if opening is not None and opening[1].isalpha():
            pair, w = opening
            observations[pair][w].add(row.page)
    choices: Alternatives = {}
    for pair, evidence in observations.items():
        counts = Counter(
            {w: len(pages) for w, pages in evidence.items() if len(pages) >= MIN_PAGES}
        )
        if len(counts) >= 2:
            choices[pair] = dict(counts.most_common())
    return choices


class Alphabet:
    """Identify sparse rows by Mass and signed distance to either boundary."""

    def __init__(self, choices: Alternatives, work: Path) -> None:
        """Order alternatives and observed earlier Masses reproducibly."""
        with (work / "counts.tsv").open(encoding="utf-8") as f:
            self.words = {line.split("\t", 1)[0]: i for i, line in enumerate(f)}
        self.openings = sorted({w for options in choices.values() for w in options})
        self.labels = {w: i for i, w in enumerate(self.openings)}
        self.stride = len(self.openings)
        self.prior = len(self.words) * (RADIUS * 2 + 1) * self.stride

    def rows(self, earlier: Words) -> Iterator[tuple[int, int]]:
        """Use zero for anywhere, positives for Start, negatives for End."""
        for i, w in enumerate(earlier):
            ordinal = self.words.get(w)
            if ordinal is None:
                continue
            base = (ordinal * (RADIUS * 2 + 1) + RADIUS) * self.stride
            yield 0, base
            if i < RADIUS:
                yield i + 1, base + (i + 1) * self.stride
            if len(earlier) - i <= RADIUS:
                yield i - len(earlier), base + (i - len(earlier)) * self.stride

    def noticed(self, rows: Rows) -> Iterator[int]:
        """Only the first post-boundary symbol is used from the second unit."""
        for early, late in pairwise(rows):
            if double(early, late) and late[0] in self.labels:
                ordinal = self.labels[late[0]]
                yield self.prior + ordinal
                for _, code in self.rows(early):
                    yield code + ordinal


def learn(
    folder: Path = SIMPLE, work: Path = WORK, *, additional: bool = False
) -> None:
    """Withhold all pages furnishing direct exchanges before learning these positions."""
    data = load(work)
    choices = discover(data)
    vocabulary = Alphabet(choices, work)
    skip = {o.page for o in data.rows}
    if additional:
        with (work / "moved.tsv").open(encoding="utf-8") as f:
            for line in f:
                cols = line.split("\t")
                if int(cols[4]) == 1:
                    skip.add(int(cols[0]))
    counts: Counter[int] = Counter()
    seen = 0
    for page, a, b in pairs(folder, "train"):
        if page not in skip:
            keys = set(vocabulary.noticed(bodies(a, data.end)))
            keys.update(vocabulary.noticed(bodies(b, data.end)))
            counts.update(keys)
            seen += bool(keys)
    name = "origins_extra.bin" if additional else "origins.bin"
    with (work / name).open("wb") as f:
        for code, n in sorted(counts.items()):
            f.write(POINT.pack(code, n))
    print("competing changes", len(choices), "pages", seen, "positions", len(counts))
    print("openings", *vocabulary.openings)


class Clue(NamedTuple):
    """A prior spelling excludes each of the competing openings at this position."""

    offset: int
    pages: int
    mass: str


def strongest(clues: Iterable[Clue], options: dict[str, int]) -> str:
    """Prefer the largest exact support and use the original majority on a tie."""
    counts: Counter[str] = Counter()
    for clue in clues:
        counts[clue.mass] = max(counts[clue.mass], clue.pages)
    return max(options, key=lambda w: counts[w])


class Matrix:
    """Use independent observations of both units on other subjects."""

    def __init__(
        self, data: Material, work: Path = WORK, *, additional: bool = False
    ) -> None:
        """Read the sparse table without consulting any held-out answers."""
        self.choices = discover(data)
        self.vocabulary = Alphabet(self.choices, work)
        self.end = data.end
        name = "origins_extra.bin" if additional else "origins.bin"
        self.counts: dict[int, int] = dict(
            POINT.iter_unpack((work / name).read_bytes())
        )

        self.support = {
            w: self.counts.get(self.vocabulary.prior + j, 0)
            for w, j in self.vocabulary.labels.items()
        }

    def evidence(self, text: Words, options: dict[str, int]) -> Iterator[Clue]:
        """Accept at least two distinct supporting pages and no competing Mass."""
        columns = {w: self.vocabulary.labels[w] for w in options}
        lookup = self.counts.get
        for offset, row in self.vocabulary.rows(text):
            winner = ""
            pages = 0
            for w, j in columns.items():
                count = lookup(row + j, 0)
                if count and winner:
                    break
                if count:
                    winner, pages = w, count
            else:
                if pages >= 2:
                    yield Clue(offset, pages, winner)

    def compare(self, text: Words, options: dict[str, int]) -> dict[str, str]:
        """Test signed offsets against their reversal, restriction and omission."""
        clues = tuple(self.evidence(text, options))
        backwards = tuple(c for c in self.evidence(text[::-1], options) if c.offset)
        window = text if len(text) <= 2 * RADIUS else text[:RADIUS] + text[-RADIUS:]
        local = tuple(c for c in self.evidence(window, options) if not c.offset)
        prior = dict(Counter({w: self.support[w] for w in options}).most_common())
        signed = tuple(c for c in clues if c.offset)
        shifted = self.evidence(text[1:] + text[:1], options)
        return {
            "mode": next(iter(options)),
            "global_mode": next(iter(prior)),
            "global_signed": strongest(signed, prior),
            "global_free": strongest((c for c in clues if not c.offset), prior),
            "global_reversed": strongest(backwards, prior),
            "window": strongest(local, options),
            "free": strongest((c for c in clues if not c.offset), options),
            "first": strongest((c for c in clues if c.offset == 1), options),
            "start": strongest((c for c in signed if c.offset > 0), options),
            "end": strongest((c for c in signed if c.offset < 0), options),
            "signed": strongest(signed, options),
            "reversed": strongest(backwards, options),
            "combined": strongest(clues, options),
            "shifted": strongest((c for c in shifted if c.offset), options),
            "interior": strongest(
                (c for c in signed if c.offset not in {1, -len(text)}), options
            ),
        }

    def adapt(self, text: Words, m: Move | None) -> dict[str, Move]:
        """Change an opening only when all competing moves have been observed."""
        if m is None:
            return {}
        slot = Choice.inspect(text, m, self.end)
        if not slot:
            return {}
        pair, w = slot
        options = self.choices.get(pair)
        if not options or w not in options:
            return {}
        earlier = (*text[: m.first], *pair.left[:-1])
        estimates = self.compare(earlier, options)
        result = {method: pair.propose(m, y) for method, y in estimates.items()}
        result["override"] = (
            result["signed"]
            if any(c.offset for c in self.evidence(earlier, options))
            else m
        )
        return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--additional",
        action="store_true",
        help="also withhold all observed reorderings",
    )
    learn(additional=parser.parse_args().additional)
