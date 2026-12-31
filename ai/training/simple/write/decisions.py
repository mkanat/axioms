"""Replay the saved decisions on every independently supplied opening."""

from __future__ import annotations

import struct
from dataclasses import dataclass
from typing import TYPE_CHECKING

from ai.training.simple.write.run import path
from ai.training.simple.write.score import validate

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

PASS = (1 << 32) - 1
ROLE = 1 << 30
TRACE = struct.Struct("<46I")
type Row = tuple[int, ...]


def articles(file: Path) -> Iterator[tuple[int, str, list[str]]]:
    """Read the separately ordered questions for reporting."""
    article = -1
    source = ""
    text: list[str] = []
    with file.open(encoding="utf-8") as f:
        for row in f:
            marker, value = row.rstrip("\n").split("\t")
            if marker == "+":
                text.append(value)
            else:
                if article >= 0:
                    yield article, source, text
                article = int(marker)
                source = value
                text = []
    if article >= 0:
        yield article, source, text


@dataclass(slots=True)
class Article:
    """One reference paragraph, including its Start and final End decisions."""

    page: int
    source: Row
    text: Row
    trace: list[Row]
    points: list[Row]
    labels: dict[str, int]

    def answers(self, method: str) -> Row:
        """Return one answer for each possible supplied opening."""
        i = self.labels[method]
        return tuple(row[i] for row in self.points)


class Ledger:
    """Bind records to the exact query order and Mass inventory once."""

    def __init__(self, prefix: Path, questions: Path) -> None:
        """Check generated claims before any subsequent diagnostic."""
        validate(prefix)
        self.prefix = prefix
        self.questions = questions
        with path(prefix, "words").open(encoding="utf-8") as f:
            self.words = [line.rstrip("\n") for line in f]
        self.ids = {word: i for i, word in enumerate(self.words)}
        names = (
            path(prefix, "labels").read_text(encoding="utf-8").splitlines()[0].split()
        )
        self.labels = {word: i + 2 for i, word in enumerate(names)}
        self.point = struct.Struct(f"<{len(names) + 2}I")

    def __iter__(self) -> Iterator[Article]:
        """Only one article at a time needs to fit in memory."""
        with (
            path(self.prefix, "point").open("rb") as records,
            path(self.prefix, "trace").open("rb") as facts,
        ):
            for page, a, b in articles(self.questions):
                source = tuple(map(self.ids.__getitem__, a.split()))
                text = tuple(map(self.ids.__getitem__, b))
                points: list[Row] = []
                trace: list[Row] = []
                for cut in range(len(text) + 1):
                    point = self.point.unpack(records.read(self.point.size))
                    if point[:2] != (page, cut):
                        raise ValueError("Wrong decision order")
                    points.append(point)
                    trace.append(TRACE.unpack(facts.read(TRACE.size)))
                yield Article(page, source, text, trace, points, self.labels)
            if records.read(1) or facts.read(1):
                raise ValueError("Surplus decisions")
