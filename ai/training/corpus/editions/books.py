"""Optionally check the held-out editions against every paragraph of PG-19 train."""

from __future__ import annotations

import subprocess
from array import array
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.corpus.editions.lookup import DEST
from ai.training.corpus.editions.overlap import Match, projected, record
from ai.training.corpus.prepare import ROOT

if TYPE_CHECKING:
    from collections.abc import Sequence

    from ai.training.corpus.editions.overlap import Verse

HERE = Path(__file__).parent


def stream(source: str, folder: Path, *, literal: bool = False) -> None:
    """Write the word IDs used by the C++ comparator, one unit per source version."""
    ids: dict[str, int] = {"": 0}
    with (folder / "text").open("wb") as f:
        array("I", [0, 0]).tofile(f)
        for v in projected(source, literal=literal):
            record = array("I", (ids.setdefault(w, len(ids)) for w in v.words))
            record.append(0)
            record.tofile(f)
    (folder / "words").write_text("".join(w + "\n" for w in ids), encoding="utf-8")


def scan(
    questions: Sequence[Verse], index: Path, directory: Path, *, literal: bool = False
) -> tuple[list[Match | None], int, int]:
    """Translate the PG index IDs and compare exact windows in one pass."""
    targets = directory / "targets"
    alphabet = directory / "alphabet"
    program = directory / "scan"
    answers = directory / "answers"
    ids: dict[str, int] = {}
    with targets.open("w", encoding="utf-8") as f:
        for t in questions:
            print(
                len(t.words),
                *(ids.setdefault(w, len(ids) + 2) for w in t.words),
                file=f,
            )
    with (
        (index / "words").open(encoding="utf-8") as data,
        alphabet.open("wb") as output,
    ):
        mapping = array(
            "I",
            (
                ids.get(w, 1) if w and (literal or w.isalpha()) else 0
                for w in (line.rstrip("\n") for line in data)
            ),
        )
        mapping.tofile(output)
    subprocess.run(
        [
            "g++",
            "-std=c++20",
            "-O3",
            "-Wall",
            "-Wextra",
            "-Werror",
            HERE / "scan.cpp",
            "-o",
            program,
        ],
        check=True,
    )
    with answers.open("w", encoding="utf-8") as f:
        result = subprocess.run(
            [program, index / "text", alphabet, targets],
            stdout=f,
            stderr=subprocess.PIPE,
            text=True,
            check=True,
        )
    lines, _, tokens, _ = result.stderr.split()
    hits: list[Match | None] = []
    with answers.open(encoding="utf-8") as data:
        for t, line in zip(questions, data, strict=True):
            begin, width, row, start = map(int, line.split())
            hits.append(
                Match(t.row, t.edition, begin, width, row, "pg19", start)
                if width
                else None
            )
    return hits, int(lines), int(tokens)


def run() -> None:
    """Check both held-out partitions together, with a separate witness per edition."""
    dev = list(projected("dev"))
    test = list(projected("test"))
    with TemporaryDirectory(dir=DEST) as directory:
        hits, lines, tokens = scan(dev + test, ROOT / "pg19" / "index", Path(directory))
    if (lines, tokens) != (37_304_246, 2_379_580_332):
        raise ValueError("Wrong PG-19 corpus")
    for split, selection in (("dev", hits[: len(dev)]), ("test", hits[len(dev) :])):
        record(split, "pg19", (h for h in selection if h is not None))


if __name__ == "__main__":
    run()
