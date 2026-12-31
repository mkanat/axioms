"""Compare issued and rival Masses using every observed subset, keeping ties."""

from __future__ import annotations

import argparse
from bisect import bisect_right
from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT
from ai.training.prose.overlap.audit import numbers
from ai.training.prose.overlap.depth.balanced import Masks
from ai.training.prose.overlap.pairs.audit import read
from ai.training.prose.overlap.pairs.prepare import SIX
from ai.training.prose.overlap.replies.joint.depth.run import (
    EARLIER,
    META,
    SOURCES,
    WITNESS,
    WRITERS,
    Choice,
)

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path


def positions(mask: int) -> tuple[int, ...]:
    """Select origins according to increasing distance bits, in reading order."""
    return (*(i for i in range(5) if mask & (1 << (4 - i))), 5)


SHAPES = tuple(positions(mask) for mask in range(1, 32))
TIGHT = {k: 1 << ((1 << (k - 1)) - 2) for k in range(2, 7)}
ALL = {k: sum(1 << j for j, s in enumerate(SHAPES) if len(s) == k) for k in range(2, 7)}


def balanced(origin: int) -> tuple[int, ...]:
    """Map balanced choices A, B and C to masks in the current search order."""
    sets = Masks(6, origin)
    return tuple(
        sum(1 << j for j, s in enumerate(SHAPES) if len(s) >= 3 and mask & sets.bits[s])
        for mask in sets.masks
    )


NEAR = balanced(4)
FAR = balanced(0)
EVIDENCE = {
    **{f"all{k}": ALL[k] for k in range(2, 7)},
    **{f"tight{k}": TIGHT[k] for k in range(2, 6)},
    **{f"gap{k}": ALL[k] ^ TIGHT[k] for k in range(2, 6)},
    **{
        f"{where}{name}": mask
        for where, masks in (("near", NEAR), ("far", FAR))
        for name, mask in zip(("3", "4A", "4B", "4C", "5", "4"), masks[:6], strict=True)
    },
}


class Evidence(NamedTuple):
    """All membership results on the two competing proposals."""

    choice: Choice
    issued: int
    rival: int

    def paired(self) -> bool:
        """Every signed pair is positive for both proposals."""
        return self.issued & self.rival & ALL[2] == ALL[2]

    def result(self) -> tuple[int, ...]:
        """Encode each comparison as 0 for issued, 1 for tie and 2 for rival."""

        def compare(mask: int) -> int:
            a = (self.issued & mask).bit_count()
            b = (self.rival & mask).bit_count()
            return 0 if a > b else 2 if b > a else 1

        return tuple(compare(mask) for mask in EVIDENCE.values())


class Outcome(NamedTuple):
    """Post-hoc evaluation from the author and independently sealed widths."""

    word: int
    short: bool
    lexical: bool
    width: int
    subsequent: int


def observations(work: Path) -> Iterator[Evidence]:
    """Keep competing proposals together at every step."""
    words = iter(read(SIX, work / "words"))
    hits = iter(read(WITNESS, work / "witnesses"))

    def presence() -> int:
        return sum(1 << i for i, pos in enumerate(next(hits)) if pos)

    for row in read(META, work / "meta"):
        a, b = next(words), next(words)
        if a[:5] != b[:5] or a[-1] == b[-1]:
            raise ValueError("Invalid pair of proposals")
        yield Evidence(
            Choice(row[0], row[1], row[2], row[3], a[:5], a[-1], b[-1]),
            presence(),
            presence(),
        )
    if next(words, None) is not None or next(hits, None) is not None:
        raise ValueError("Unused evidence")


class Author:
    """Keep only the two needed widths per request in memory."""

    def __init__(self, base: Path, split: str, work: Path) -> None:
        """Open reference data only after the training search."""
        data = base / split
        self.first = [p - i - 2 for i, p in enumerate(numbers(data / "starts"))]
        self.text = numbers(data / "text")
        self.letters = (data / "letters").read_bytes()
        self.widths: dict[int, tuple[int, int]] = {}
        queries = {row[1] for row in read(META, work / "meta")}
        with (base / "literal" / (split + ".one")).open(
            "rb", buffering=1 << 20
        ) as stream:
            for rid in sorted(queries):
                stream.seek(rid * 32)
                raw = stream.read(36)
                self.widths[rid] = (
                    int.from_bytes(raw[:4], "little"),
                    int.from_bytes(raw[32:], "little"),
                )

    def read(self, q: Choice) -> Outcome:
        """Read the following position, allowing End, and check prior alignment."""
        rid = q.request
        row = bisect_right(self.first, rid) - 1
        pos = rid + row + 2
        if rid - self.first[row] < 4 or tuple(self.text[pos - 4 : pos + 1]) != q.left:
            raise ValueError("Incorrect visible origins")
        word = self.text[pos + 1]
        width, subsequent = self.widths[rid]
        lexical = bool(word) and all(
            self.letters[x] for x in (*q.left, q.issued, q.rival, word)
        )
        return Outcome(word, width < 5, lexical, width, subsequent)


def panels(e: Evidence, actual: Outcome) -> Iterator[str]:
    """Impose the same evidence requirements on the two candidates."""
    both = e.issued & e.rival
    yield "all"
    if actual.short:
        yield "short"
    if e.choice.sparse:
        yield "sparse"
    if actual.lexical:
        yield "lexical"
    if both & TIGHT[3]:
        yield "tight"
        if actual.lexical:
            yield "lexical_tight"
    for where, masks in (("near", NEAR), ("far", FAR)):
        for idx, name in ((0, "3"), (5, "4")):
            if both & masks[idx] == masks[idx]:
                yield where + name
    if e.choice.writer >= len(EARLIER):
        yield "source_" + SOURCES[e.choice.source]


class Count:
    """Retain both orientations on all groups without discarding any ties."""

    def __init__(self) -> None:
        """Each metric has three possible outcomes."""
        self.n = 0
        self.preferences = [[0, 0, 0] for _ in EVIDENCE]

    def record(self, result: tuple[int, ...]) -> None:
        """Count strict preferences separately for every comparison."""
        self.n += 1
        for counts, v in zip(self.preferences, result, strict=True):
            counts[v] += 1

    def show(self, writer: str, panel: str, condition: str) -> None:
        """Emit issued preferences, ties and rival preferences in that order."""
        print(
            writer,
            panel,
            condition,
            self.n,
            *("/".join(map(str, r)) for r in self.preferences),
        )


def report(base: Path, split: str, work: Path) -> None:
    """Condition on each possible correct choice, retaining the full denominator."""
    author = Author(base, split, work)
    counts: dict[tuple[str, str, str], Count] = defaultdict(Count)
    for e in observations(work):
        q = e.choice
        actual = author.read(q)
        outcome = (
            "issued"
            if actual.word == q.issued
            else "rival"
            if actual.word == q.rival
            else "neither"
        )
        marks = e.result()
        if q.writer < len(EARLIER) and not e.paired():
            raise ValueError("Previously qualified signed pair absent")
        groups = ("", "paired_") if e.paired() and q.writer >= len(EARLIER) else ("",)
        for panel in panels(e, actual):
            for group in groups:
                key = WRITERS[q.writer], group + panel
                counts[(*key, "all")].record(marks)
                counts[(*key, outcome)].record(marks)
    print("writer panel correct n", *EVIDENCE)
    for key, count in sorted(counts.items()):
        count.show(*key)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("The pilot includes development only")
    root = ROOT / "prose" / "pilot" if args.pilot else ROOT
    source = root / "prose"
    report(
        source,
        args.split,
        source / "overlap" / "replies" / "joint" / "depth" / args.split,
    )
