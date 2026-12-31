"""Keep each primary first choice only when a second recorded ballot agrees."""

from __future__ import annotations

import argparse
import csv
import subprocess
from bisect import bisect_right
from itertools import starmap
from pathlib import Path
from struct import Struct
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.joint.check.collect import PRIMARY, SAMPLE, Corpus, draw, words
from ai.training.prose.joint.check.mirror import triggered
from ai.training.prose.joint.check.replay import (
    CHOICES,
    HERE,
    RESULT,
    ROW_BYTES,
    WIDTH,
    Record,
)

if TYPE_CHECKING:
    from collections.abc import Iterator

BODY = Struct("<128s10I")
KEY = Struct("<II")
CELLS = CHOICES.index("cells")
NEAREST = CHOICES.index("nearest")
CONTINUOUS = CHOICES.index("continuous")
PRIORITY = CHOICES.index("priority")
SILENT = 2**32 - 1


def build(directory: Path) -> Path:
    """Build the corroboration program without depending on writer headers."""
    binary = directory / "confirm"
    subprocess.run(
        [
            "g++",
            "-std=c++20",
            "-O3",
            "-Wall",
            "-Wextra",
            "-Werror",
            HERE / "confirm.cpp",
            "-o",
            binary,
        ],
        check=True,
    )
    return binary


def issue(source: Corpus) -> None:
    """Read only filed choices, retained intervals and any remaining training words."""
    binary = build(source.work)
    primary = source.ledger / f"{source.split}.primary"
    with TemporaryDirectory(dir=source.work) as folder:
        temporary = Path(folder)
        subprocess.run(
            [
                binary,
                source.root / "links" / "index" / "text",
                source.ledger / f"{source.split}.rows",
                primary,
                source.work,
                temporary,
            ],
            check=True,
        )
        if (temporary / "with_priority").read_bytes() != primary.read_bytes():
            raise ValueError("Primary self-corroboration changed the filed reply")
        for name in ("confirmed", *(f"with_{method}" for method in CHOICES)):
            (temporary / name).replace(source.work / name)


class Evidence(NamedTuple):
    """All ten choices, with the site supplying each first Mass."""

    number: int
    distance: int
    ballots: tuple[Record, ...]
    offered: tuple[int, ...]

    @classmethod
    def parse(cls, body: bytes, offered: tuple[int, ...]) -> Evidence:
        """Unpack the exact original row and the corresponding ten words."""
        n, d = KEY.unpack_from(body)
        ballots = tuple(starmap(Record, RESULT.iter_unpack(body[KEY.size :])))
        if len(offered) != len(CHOICES) or len(body) != ROW_BYTES:
            raise ValueError("Different number of votes")
        if any(
            bool(r.address) == (word == SILENT)
            for r, word in zip(ballots, offered, strict=True)
        ):
            raise ValueError("Silent word with a real address or vice versa")
        return cls(n, d, ballots, offered)

    @property
    def chosen(self) -> int:
        """The primary proposal always differs from the literal choice here."""
        return self.offered[PRIORITY]

    @property
    def main(self) -> Record:
        """The original ballot compared with all of the other votes."""
        return self.ballots[PRIORITY]

    @property
    def agrees(self) -> bool:
        """Cells and primary may use two different sites."""
        return self.chosen == self.offered[CELLS]

    def alignment(self, w: int, *, outside: bool) -> tuple[str, str]:
        """Distinguish the status of X and W from that of X, W and Y together."""
        nearest = self.ballots[NEAREST]
        f = self.main.rank % WIDTH
        if not triggered(self.main.rank, w) or not f <= nearest.rank <= w:
            raise ValueError("Inconsistent W, K or F at a primary change")
        if self.ballots[CONTINUOUS].rank // WIDTH != nearest.rank:
            raise ValueError("Different maximum ending lengths")
        if nearest.rank < w:
            return "x_absent", "xy_absent"
        kind = "x_winner" if f == w else "x_other"
        observed = {self.offered[k] for k in (NEAREST, CONTINUOUS)}
        if len(observed) > nearest.choices:
            raise ValueError("Impossible number of nearest candidates")
        if f == w or self.chosen in observed:
            if outside:
                raise ValueError("Observed an independently absent ending")
            return kind, "xy_confirmed"
        if outside or len(observed) == nearest.choices:
            return kind, "xy_absent"
        return kind, "xy_unknown"

    def support(self, old: int) -> list[str]:
        """Partition supporting rows and positions only when the two votes agree."""
        if not self.agrees:
            return ["cells_one" if self.offered[CELLS] == old else "cells_other"]
        c = self.ballots[CELLS]
        k = self.main.rank // WIDTH
        if c.rank < k or c.votes < self.main.votes:
            raise ValueError("Cells lost evidence for the original winning word")
        return [
            "cells_primary",
            "same_site" if self.main.address == c.address else "different_site",
            "extra_rows" if c.votes > self.main.votes else "same_rows",
            "extra_positions" if c.rank > k else "same_positions",
        ]


class Cut(NamedTuple):
    """Evaluation information about a frozen reply."""

    record: Evidence
    page: int
    old: int
    actual: int
    w: int
    literal: tuple[int, int]

    def key(self) -> tuple[int, ...]:
        """Match every original ballot field except the source address."""
        return (self.w, self.record.distance, *self.record.main[1:])


def widths(source: Corpus, previous: memoryview[int]) -> Iterator[tuple[int, int, int]]:
    """Reuse the training scan's independent author and proposed ending checks."""
    skip = (source.work / "sample").stat().st_size // SAMPLE.size
    lengths = iter((source.work / "widths").read_bytes()[skip:])
    selected = words(source.work / "selected")
    for i, n in enumerate(words(source.work / "active")):
        actual = next(lengths)
        if previous[n] != selected[6 * i]:
            yield n, actual, next(lengths)
    if next(lengths, None) is not None:
        raise ValueError("Extra ending lengths")


def audit_sample(source: Corpus, filed: bytes) -> dict[int, tuple[int, ...]]:
    """Independently reconstruct the original sample and read its raw choices."""
    expected = [
        PRIMARY.unpack_from(filed, i * PRIMARY.size)[0]
        for i in draw(len(filed) // PRIMARY.size, 4096, "changes")
    ]
    with (source.work / "stability.tsv").open(encoding="utf-8") as stream:
        selected = {
            int(row["cut"]): tuple(int(row[f"vote_{k}"]) for k in CHOICES)
            for row in csv.DictReader(stream, delimiter="\t")
        }
    if list(selected) != expected:
        raise ValueError("Different sample of development changes")
    return selected


def accepted(source: Corpus, filed: bytes) -> Iterator[Evidence]:
    """Verify every compact control reply and the original change set in order."""
    data = (source.work / "confirmed").read_bytes()
    ledgers = [
        PRIMARY.iter_unpack((source.work / f"with_{key}").read_bytes())
        for key in CHOICES
    ]
    for row, stored in zip(
        PRIMARY.iter_unpack(filed), BODY.iter_unpack(data), strict=True
    ):
        choice = Evidence.parse(stored[0], stored[1:])
        if (choice.number, choice.chosen) != row[:2]:
            raise ValueError("Different primary site")
        for vote, ledger in zip(choice.offered, ledgers, strict=True):
            if vote == choice.chosen and next(ledger, None) != row:
                raise ValueError("Different accepted reply")
        yield choice
    if any(next(ledger, None) for ledger in ledgers):
        raise ValueError("Extra accepted record")


class Scoring:
    """Join outcomes only after corroboration has been decided and written."""

    def __init__(self, source: Corpus) -> None:
        """Mark all articles represented in the sample before reading outcomes."""
        self.source = source
        self.filed = (source.ledger / f"{source.split}.primary").read_bytes()
        self.original = words(source.work / "original")
        self.letters = (source.prose / source.split / "letters").read_bytes()
        self.pages = words(source.prose / source.split / "pages")
        self.overlap = words(source.prose / "overlap" / f"{source.split}.rows")
        self.sample = audit_sample(source, self.filed)
        self.used = {self.pages[bisect_right(source.first, n) - 1] for n in self.sample}

    def complete(self) -> tuple[int, int, int]:
        """Count every ordinary opening, including misses and explicit End."""
        before = 0
        for index in range(len(self.pages)):
            a, b = self.source.first[index : index + 2]
            actual = self.source.text[a + index + 3 : b + index + 3]
            before += sum(
                x == y for x, y in zip(actual, self.original[a:b], strict=True)
            )
        return len(self.original), len(set(self.pages)), before

    def labels(self, cut: Cut, row: int, target: int, proposed: int) -> list[str]:
        """Preserve separate absence, screen and sampling groups."""
        r = cut.record
        n = r.number
        outside = bool(r.chosen and proposed <= cut.w)
        labels = ["all", *r.support(cut.old), *r.alignment(cut.w, outside=outside)]
        if n in self.sample:
            if (
                tuple(cut.old if y == SILENT else y for y in r.offered)
                != self.sample[n]
            ):
                raise ValueError("Different raw vote on a sampled change")
            labels.append("sample")
        else:
            labels.append("other_changes")
        if cut.page not in self.used:
            labels.append("other_pages")
        if outside:
            labels.append("outside_ending")
            if "x_absent" in labels:
                labels.append("both_absent")
        if not any(self.overlap[2 * row : 2 * row + 2]):
            labels.append("clear")
        if self.letters[cut.actual]:
            labels.append("alphabetic")
        if n >= self.source.first[row] + 4:
            if cut.actual and target < 6:
                labels.append("author_new")
            if r.chosen and proposed < 6:
                labels.append("proposal_new")
        return labels

    def changes(self) -> Iterator[tuple[Cut, list[str]]]:
        """Pair accepted records with labels for the same original openings."""
        actual_widths = widths(self.source, self.original)
        for evidence, (n, author, proposed) in zip(
            accepted(self.source, self.filed), actual_widths, strict=True
        ):
            if evidence.number != n or self.original[n] == evidence.chosen:
                raise ValueError("Unmatched primary decision")
            row = bisect_right(self.source.first, n) - 1
            one = self.source.one[8 * n : 8 * n + 8]
            cut = Cut(
                evidence,
                self.pages[row],
                self.original[n],
                self.source.text[n + row + 3],
                one[0],
                (int(bool(one[7] & 4)), int(one[6] == 1)),
            )
            yield cut, self.labels(cut, row, author, proposed)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", choices=("pilot", "dev", "test"))
    issue(Corpus(parser.parse_args().dataset))
