"""Ask for a rewrite with no opening, with an earlier example or just before a repeat."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.encyclopedia import tokenize
from ai.training.editions.write.reverse.local import START, Boundaries
from ai.training.editions.write.run import END, OUT, Direction

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.editions.write.run import Seq

HERE = Path(__file__).parent
DATA = OUT / "repeat"
PROMPTS = HERE / "prompts"
AUTHORS = ("rail", "lab", "hall", "garden")
FRESH = "prompts"
TRANSFER = Direction("bsb", "asv")


class Location(NamedTuple):
    """The unique two flanks on each side of a single token."""

    left: Seq
    right: Seq

    @classmethod
    def at(cls, a: Boundaries, i: int) -> Location | None:
        """Allow Start and End, retaining uniqueness in the source."""
        left = a.row[max(0, i - 1) : i + 1]
        right = a.row[i + 2 : i + 4]
        if a.offsets[left] < 0 or a.offsets[right] < 0:
            return None
        return cls(left, right)

    def in_reference(self, b: Boundaries) -> int | None:
        """Locate one lexical token between the same unique flanks in a reference."""
        u, v = b.offsets.get(self.left, -1), b.offsets.get(self.right, -1)
        if u < 0 or v != u + len(self.left) + 1 or not b.row[v - 1][0].isalnum():
            return None
        return v - 2

    def early(self, target: Seq, x: str) -> int | None:
        """Take the first visible pair of flanks around a different word."""
        b = (START, *target)
        for p, w in enumerate(target):
            if w == x or not w[0].isalnum():
                continue
            if (
                b[max(0, p + 1 - len(self.left)) : p + 1] == self.left
                and b[p + 2 : p + 2 + len(self.right)] == self.right
            ):
                return p
        return None


class Truth(NamedTuple):
    """A locatable pair of reference words, obtained only at scoring."""

    first: int
    second: int


@dataclass(frozen=True)
class Question:
    """The identified pair of source positions and target opening."""

    i: int
    j: int
    prior: int
    begin: int
    x: Seq
    prefix: Seq

    def message(self) -> str:
        """Emit no address, answer, target length or desired grammatical category."""
        source = " ".join(self.x)
        key = sha256(f"borrow|{source}|{self.i}|{self.j}".encode()).digest()
        order = int.from_bytes(key[:8])
        return f"{self.i} {self.j} {self.prior} {self.begin} {order}\t{source}\t{' '.join(self.prefix)}\n"


class Case(NamedTuple):
    """A writing request and fields for later evaluation."""

    row: int
    kind: str
    q: Question
    y: Seq
    label: str = ""

    def locate(self) -> Truth | None:
        """Find the two genuine correspondences after the forecasts are sealed."""
        q = self.q
        if self.label:
            return Truth(q.i, q.j)
        a = Boundaries.make((*q.x, END))
        b = Boundaries.make((*self.y, END))
        left, right = Location.at(a, q.i), Location.at(a, q.j)
        if left is None or right is None:
            return None
        u = left.in_reference(b)
        v = right.in_reference(b)
        if u is None or v is None or v < u + 3 or self.y[u] == q.x[q.i]:
            return None
        if q.prefix and (u != q.prior or (self.kind == "near" and v != len(q.prefix))):
            return None
        return Truth(u, v)


def positions(x: Seq) -> Iterator[tuple[int, int]]:
    """Use the first two occurrences of each lexical Mass, separated by two others."""
    ix: dict[str, list[int]] = defaultdict(list)
    for i, w in enumerate(x):
        if w[0].isalnum():
            ix[w].append(i)
    for entries in ix.values():
        if len(entries) >= 2 and entries[1] - entries[0] >= 3:
            yield entries[0], entries[1]


def requests(x: Seq, y: Seq, row: int) -> Iterator[Case]:
    """Only the observed beginning, ending at a recognized boundary, enters a request."""
    a = Boundaries.make((*x, END))
    for i, j in positions(x):
        yield Case(row, "free", Question(i, j, -1, 0, x, ()), y)
        spot = Location.at(a, i)
        if spot is None:
            continue
        p = spot.early(y, x[i])
        if p is None:
            continue
        yield Case(row, "early", Question(i, j, p, i + 3, x, y[: p + 3]), y)
        if a.offsets[x[j - 2 : j]] < 0:
            continue
        for k in range(p + 3, len(y) + 1):
            if y[k - 2 : k] == x[j - 2 : j]:
                yield Case(row, "near", Question(i, j, p, j, x, y[:k]), y)
                break


def split_words(s: str) -> Seq:
    """Tokenize authored requests exactly as the writing experiment does."""
    return tuple(tokenize(s.casefold()).split())


class Prompt(NamedTuple):
    """A deliberately controlled change of number."""

    key: str
    label: str
    source: Seq
    singular: Seq
    plural: Seq

    @classmethod
    def parse(cls, line: str) -> Prompt:
        """Convert one tab-separated instruction to three token strings."""
        key, label, *texts = line.split("\t")
        return cls(key, label, *(split_words(s) for s in texts))

    def cases(self, row: int) -> Iterator[Case]:
        """Supply just the beginning or the direct context before the second word."""
        x = self.source
        p = x.index("you", 1)
        for name, y in [("singular", self.singular), ("plural", self.plural)]:
            for kind, k in [("early", 3), ("near", p)]:
                yield Case(
                    row,
                    kind,
                    Question(0, p, 0, k, x, y[:k]),
                    y,
                    self.label + "-" + name,
                )


def prompts() -> Iterator[Prompt]:
    """Keep author order explicit."""
    for name in AUTHORS:
        for line in (PROMPTS / f"{name}.tsv").read_text(encoding="utf-8").splitlines():
            yield Prompt.parse(line)


def cases(d: Direction, split: str) -> Iterator[Case]:
    """Keep the original editions separate and test authored prompts in one direction."""
    if split == FRESH:
        if d != TRANSFER:
            raise ValueError("Unexpected direction for authored inputs")
        for i, p in enumerate(prompts()):
            yield from p.cases(i)
        return
    for i, (x, y) in enumerate(d.examples(split)):
        yield from requests(x, y, i)
