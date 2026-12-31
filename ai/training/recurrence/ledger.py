"""Join sealed continuations to their original sites and paired comparisons."""

from __future__ import annotations

import csv
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT
from ai.training.corpus.articles.lookup import Articles
from ai.training.corpus.articles.overlap import LIMIT, OUT, read
from ai.training.recurrence.openings import Vocab
from ai.training.recurrence.survey import DIRECTORY

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

type Seq = tuple[int, ...]
type Record = dict[str, str]
MAIN = ("literal", "column", "move", "step", "base", "base_step", "after", "after_step")
CONTROL = ("whole", "column", "refresh")
NAME = "encyclopedia"
DATA = DIRECTORY / NAME
SOURCE = ROOT / NAME
SIMPLE = DIRECTORY / "suffix"


class Vote(NamedTuple):
    """The count, tie flag, first supporting site and offset of X (6 if none)."""

    count: int
    tied: int
    first: int
    step: int


class Trial(NamedTuple):
    """One aligned writing position, retaining all the candidate replies."""

    row: int
    cut: int
    visible: Seq
    answer: Seq
    clear: bool
    data: Record
    fixed: Record
    replies: dict[str, Seq]

    def vote(self, name: str) -> Vote:
        """Read provenance for the winner."""
        return Vote(*map(int, self.data[name + "_vote"].split()))

    def replace(self, name: str, offset: int) -> Seq:
        """Keep the selected position and vary only what is written there."""
        at = self.vote(name).step
        w = int(self.data["w"])
        original = self.replies[name]
        if at == 6:
            return original
        if original[at : at + w] != self.visible[: min(w, 6 - at)]:
            msg = "Moved text disagrees with proposed site"
            raise ValueError(msg)
        return (original[:at] + self.visible[offset : offset + w] + original[at + w :])[
            :6
        ]


def records(path: Path) -> Iterator[Record]:
    """Read a writer's predictions in page and cut order."""
    with path.open(encoding="utf-8") as f:
        yield from csv.DictReader(f, delimiter="\t")


def numbers(s: str) -> Seq:
    """Parse one continuation or a prefix record."""
    return tuple(map(int, s.split()))


def load(split: str) -> Vocab:
    """Reconstruct exactly the IDs available to this run."""
    v = Vocab(SOURCE / "index")
    with (DATA / f"{split}.new").open(encoding="utf-8") as f:
        for i, s in enumerate(f, v.first_new):
            if v.encode(s) != [i]:
                msg = "Inconsistent spelling table"
                raise ValueError(msg)
    return v


def clean(split: str) -> set[int]:
    """Exclude leads duplicated wholly or in ≥32 tokens anywhere in full training."""
    a = Articles(split)
    flags = {r for r, m in read(OUT / f"{split}.tsv") if m.whole or m.width >= LIMIT}
    return {r for r in range(len(a)) if a.rows[r] not in flags}


def trials(split: str, v: Vocab) -> Iterator[Trial]:
    """Verify the prefix, original position and control before reading the answer."""
    kept = clean(split)
    current = -1
    full: Seq = ()
    last = (-1, -1)
    with (
        (SOURCE / f"{split}.txt").open(encoding="utf-8") as lines,
        (DATA / f"{split}.requests").open(encoding="utf-8") as requests,
        (DATA / f"{split}.cuts").open(encoding="utf-8") as cuts,
    ):
        raw = records(DATA / f"{split}.tsv")
        basic = records(SIMPLE / f"{split}.tsv")
        for entry, position, d, f in zip(requests, cuts, raw, basic, strict=True):
            row, q = numbers(position)
            values = numbers(entry)
            if (row, q) <= last or any(
                (int(t["row"]), int(t["cut"])) != (row, q) for t in (d, f)
            ):
                msg = "Not the same openings"
                raise ValueError(msg)
            last = (row, q)
            while current < row:
                current += 1
                full = (*v.encode(next(lines)), 0)
            prefix = full[:q]
            if values[:2] != (row, q) or values[2 : q + 2] != prefix or 0 in prefix:
                msg = "Mismatch with the visible Masses"
                raise ValueError(msg)
            answers = {method: numbers(d[method]) for method in MAIN}
            answers.update({"end_" + method: numbers(f[method]) for method in CONTROL})
            yield Trial(row, q, prefix, full[q : q + 6], row in kept, d, f, answers)
