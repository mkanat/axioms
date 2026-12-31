"""Repeat the column comparison on the same proposals and record its controls."""

from __future__ import annotations

import argparse
import subprocess
import tempfile
from pathlib import Path
from struct import Struct
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.opening.interior.audit import ballots
from ai.training.prose.opening.interior.mutual.ledger import trials
from ai.training.prose.opening.interior.mutual.run import OUT
from ai.training.prose.opening.interior.resolve.run import pad
from ai.training.prose.opening.interior.run import directories
from ai.training.prose.opening.ledger import (
    WRITTEN,
    Matrix,
    Text,
    decisions,
    mapped,
    numbers,
)
from ai.training.prose.opening.run import compile_cpp

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.prose.opening.interior.mutual.ledger import Trial
    from ai.training.prose.opening.ledger import Decision, Tokens

HERE = Path(__file__).parent
WORK = OUT / "columns"
METHODS = (
    "g_only",
    "a_only",
    "d_only",
    "joint",
    "joint_d",
    "g_count",
    "g_count_d",
    "d_count",
    "d_count_d",
    "first",
    "first_d",
    "internal",
    "internal_a",
    "flipped",
    "flipped_d",
)
CONTROLS = ("one_col", "all_col", "switched", "column", "column_tie")
RECORD = Struct(f"<{6 + len(METHODS)}I")
SAVED = Struct(f"<{1 + 6 * len(CONTROLS)}I")


class Choice(NamedTuple):
    """Last shared position, breadth at the first and final offers on each side."""

    number: int
    depth: int
    shared: int
    maxima: int
    g: int
    d: int
    labels: Tokens


class Prior:
    """Recover suffix and alignment choices from training addresses."""

    def __init__(self, split: str) -> None:
        """Map the training text, observations and earlier votes."""
        src, opening, _ = directories("full")
        self.train = Text(src / "links" / "index")
        self.target = Text(src / "prose" / split)
        self.matrix = Matrix(opening)
        self.one = numbers(src / "prose" / "literal" / f"{split}.one")

    def read(self, d: Decision) -> tuple[Tokens, Tokens, Tokens]:
        """Expand the first positions of X only after choosing the complete proposal."""
        i = 8 * d.number
        origin = self.one[i + 5]
        suffix = pad(tuple(self.train.text[origin + 1 : origin + 7]))
        site = self.matrix.site(d.step.index)
        answer = pad(site.answer(self.train, self.target.row(d.row, d.width), d.width))
        switch = d.length > self.one[i] or site.step < 6
        return suffix, answer, answer if switch else suffix


def controls(split: str, out: Path) -> None:
    """Rebuild the earlier column methods without consulting the reference text."""
    _, opening, original = directories("full")
    source = Prior(split)
    old = decisions(opening / f"{split}.votes")
    d = next(old)
    saved = WRITTEN.iter_unpack(mapped(opening / f"{split}.column"))
    record = next(saved, None)
    with out.open("wb") as f:
        for b in ballots(original / f"{split}.ballots"):
            if not source.one[8 * b.number + 7] & 1:
                continue
            while d.number < b.number:
                d = next(old)
            while record and record[0] < b.number:
                record = next(saved, None)
            if b.number != d.number or not d.move.tie:
                raise ValueError("Earlier double tie missing")
            suffix, answer, changed = source.read(d)
            prior = record[1:] if record and record[0] == b.number else suffix
            if changed != prior:
                raise ValueError("Incorrect previous column answer")
            f.write(
                SAVED.pack(
                    b.number, *suffix, *answer, *changed, *b.replies[10], *b.replies[12]
                )
            )


def records(split: str) -> Iterator[tuple[Trial, Choice, dict[str, Tokens]]]:
    """Match stored choices to the original double ties."""
    votes = RECORD.iter_unpack(mapped(WORK / f"{split}.votes"))
    prior = SAVED.iter_unpack(mapped(WORK / f"{split}.prior"))
    for t, v, p in zip(trials(split), votes, prior, strict=True):
        if (
            t.menu.h.number != v[0]
            or p[0] != v[0]
            or bool(t.choices.outside) != bool(v[1])
        ):
            raise ValueError("Eligibility or first shared column changed")
        c = Choice(v[0], v[1], v[2], v[3], v[4], v[5], v[6:])
        words = {i: t.menu.words(i) for i in set(c.labels)}
        complete = {k: words[i] for k, i in zip(METHODS, c.labels, strict=True)}
        complete.update((k, p[1 + 6 * j : 7 + 6 * j]) for j, k in enumerate(CONTROLS))
        yield t, c, complete


def write(split: str) -> None:
    """Publish only after the earlier addresses and votes agree."""
    WORK.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=WORK) as temp:
        directory = Path(temp)
        exe = compile_cpp(HERE / "columns.cpp", directory)
        votes = directory / f"{split}.votes"
        old = directory / f"{split}.prior"
        subprocess.run([exe, OUT / f"{split}.offers", votes], check=True)
        controls(split, old)
        for path in (votes, old):
            path.replace(WORK / path.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    write(parser.parse_args().split)
