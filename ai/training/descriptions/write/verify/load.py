"""Read only the requests, issued alternatives and paired training text."""

from __future__ import annotations

import hashlib
import mmap
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable

    from ai.training.descriptions.write.verify.positions import Words

DATA = Path("tmp/symbols/descriptions")
ROOT = DATA / "write"
PREFIX = [
    "literal",
    "literal_column",
    "longest",
    "popular",
    "shared",
    "repeated",
    "reciprocal",
    "consistent",
    "shared_column",
    "moved_column",
    "reopen",
    "wider",
]
BLANK = [
    *PREFIX,
    "closest",
    "individual",
    "frequency",
    "shared_wider",
    "shared_extra",
    "extra",
    "less",
    "more",
    "both",
    "equal",
    "first",
    "shift",
    "inverse",
    "reopen_raw",
    "confirmed",
    "donor",
    "later",
]

type Key = tuple[int, int]
type Samples = dict[Key, Request]


@dataclass(slots=True)
class Request:
    """Original words and emitted replies. A nonzero cut already supplies its whole prefix."""

    page: int
    cut: int
    tokens: list[str]
    replies: dict[str, tuple[str, list[str]]] = field(default_factory=dict)

    def words(self) -> set[str]:
        """Collect the spellings whose numbers are needed to compare replies."""
        out = set(self.tokens)
        for _, words in self.replies.values():
            out.update(words)
        return out


def sample(base: Path, split: str, *, pilot: bool) -> set[int]:
    """Choose pages without consulting the words of the author's answer."""
    steady = set()
    disagree = []
    with (
        (base / f"{split}.shared.blank.tsv").open(encoding="utf-8") as original,
        (base / f"{split}.repeated.blank.tsv").open(encoding="utf-8") as changed,
    ):
        for i, (a, b) in enumerate(zip(original, changed, strict=True)):
            if not a.startswith(f"{i}\t0\t") or not b.startswith(f"{i}\t0\t"):
                raise ValueError(f"Missing blank decision {i}")
            if pilot or i % 257 == 111:
                steady.add(i)
            if a != b:
                disagree.append(i)
    if not pilot:
        disagree.sort(key=lambda x: hashlib.sha256(str(x).encode()).digest())
        steady.update(disagree[:128])
    return steady


def requests(folder: Path, base: Path, split: str, pages: set[int]) -> Samples:
    """Attach each issued alternative to the original request in memory."""
    selected: Samples = {}
    for stage, labels in (("blank", BLANK), ("prefix", PREFIX)):
        with (folder / f"{split}.{stage}.tsv").open(encoding="utf-8") as f:
            for line in f:
                if int(line.partition("\t")[0]) not in pages:
                    continue
                p, k, visible, prefix = line.rstrip("\n").casefold().split("\t")
                i, cut = int(p), int(k)
                if cut != len(prefix.split()) or (i, cut) in selected:
                    raise ValueError("Incorrect cut")
                if cut and visible.split() != selected[(i, 0)].tokens:
                    raise ValueError("The paragraph changed")
                selected[(i, cut)] = Request(
                    i, cut, (prefix if cut else visible).split()
                )
        for label in labels:
            with (base / f"{split}.{label}.{stage}.tsv").open(encoding="utf-8") as f:
                for line in f:
                    if int(line.partition("\t")[0]) not in pages:
                        continue
                    p, k, state, text = line.rstrip("\n").split("\t")
                    q = selected[(int(p), int(k))]
                    if label in q.replies or text != " ".join(text.split()):
                        raise ValueError("Malformed reply")
                    q.replies[label] = state, text.split()
    if {i for i, k in selected if not k} != pages:
        raise ValueError("Incomplete sampled requests")
    return selected


def numbers(index: Path, examples: Iterable[Request]) -> dict[str, int]:
    """Use the training numbers and deliberately reverse unknown spellings."""
    needed = {w for example in examples for w in example.words()}
    ids = {}
    count = 0
    with (index / "words").open(encoding="utf-8") as f:
        for i, line in enumerate(f):
            word = line.removesuffix("\n")
            if (i == 0) != (not word):
                raise ValueError("Incorrect End ID")
            count = i + 1
            if word in needed:
                ids[word] = i
    ids.update(
        {
            word: i
            for i, word in enumerate(sorted(needed - ids.keys(), reverse=True), count)
        }
    )
    return ids


def packed(path: Path) -> memoryview[int]:
    """Map one file of 32-bit IDs."""
    with path.open("rb") as f:
        return memoryview(mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)).cast("I")


class Text:
    """Use paragraph starts and raw words without reading any site index."""

    def __init__(self, path: Path) -> None:
        """Open the two arrays in a row stream."""
        self.starts = packed(path / "starts")
        self.text = packed(path / "text")

    def row(self, page: int) -> Words:
        """Return the tokens before the page boundary."""
        return tuple(self.text[self.starts[page] : self.starts[page + 1] - 1])

    def tail(self, start: int) -> Words:
        """Cut at the first End after a supplied position."""
        k = start
        while self.text[k]:
            k += 1
        return tuple(self.text[start:k])


class Pairs:
    """Keep both observed rows. Joint and frequency counts are checked before use."""

    def __init__(self, index: Path) -> None:
        """Open the long and short text arrays."""
        self.prose = Text(index / "source")
        self.names = Text(index / "short")
        self.observed = packed(index / "observed")
        self.frequency = packed(index / "frequency")


def check_raw(index: Path, pairs: Pairs, *, folder: Path = DATA) -> int:
    """Read the rehearsal from the original separate files, checking every Mass and End."""
    n = len(pairs.frequency)
    words = (index / "words").read_text(encoding="utf-8").splitlines()
    unique = dict.fromkeys([""])
    with (
        (folder / "train.first.txt").open(encoding="utf-8") as a,
        (folder / "train.clean.txt").open(encoding="utf-8") as b,
    ):
        for i in range(n):
            left, right = next(a).casefold().split(), next(b).casefold().split()
            if not left or not right:
                left.clear()
                right.clear()
            for line, expected in (
                (left, pairs.prose.row(i)),
                (right, pairs.names.row(i)),
            ):
                if line != [words[w] for w in expected]:
                    raise ValueError(f"Changed words in training page {i}")
                for w in line:
                    unique[w] = None
    if list(unique) != words:
        raise ValueError("Different numbering")
    return n


def traces(base: Path, split: str, pages: set[int]) -> dict[int, list[Words]]:
    """Read each retained alignment, with no access to held-out descriptions."""
    chosen: dict[int, list[Words]] = {i: [] for i in pages}
    with (base / f"{split}.evidence.tsv").open(encoding="ascii") as rows:
        for line in rows:
            p, _, fields = line.partition("\t")
            if (i := int(p)) in pages:
                chosen[i].append(tuple(map(int, fields.split())))
    return chosen
