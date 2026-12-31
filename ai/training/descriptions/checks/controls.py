"""Compare using paragraph length, the Masses at the two edges and both together."""

from __future__ import annotations

import argparse
import subprocess
from array import array
from contextlib import ExitStack
from itertools import islice
from pathlib import Path
from struct import Struct
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.descriptions.checks.exposure import Index
from ai.training.descriptions.checks.requests import (
    DATA,
    PILOT_DEV,
    PILOT_TRAIN,
    location,
)

if TYPE_CHECKING:
    from collections.abc import Iterator

type Shape = tuple[int, str, str, str, str, str]
RULES = (
    "common",
    "length",
    "first",
    "last",
    "letter",
    "head",
    "tail",
    "edges",
    "both_width",
)
ROW = Struct("<9I")


def shape(text: str) -> Shape:
    """Keep both literal final punctuation and the last alphabetic Mass."""
    row = text.casefold().split()
    if not row:
        return 0, "", "", "", "", ""
    last = next((w for w in reversed(row) if w.isalpha()), "")
    a, b = (row[1], row[-2]) if len(row) > 1 else ("", "")
    return len(row), row[0], a, b, row[-1], last


def summaries(path: Path, n: int | None) -> Iterator[Shape]:
    """Read each article independently, retaining empty rows."""
    with path.open(encoding="utf-8") as rows:
        for line in islice(rows, n):
            yield shape(line)


def inputs(source: Path, queries: Path, dest: Path, *, pilot: bool) -> int:
    """Retain equality only. A training token absent from all probes never matches."""
    q = list(summaries(queries, PILOT_DEV if pilot else None))
    ids = {"": 1}
    for row in q:
        for w in row[1:]:
            ids.setdefault(w, len(ids) + 1)
    buf = array("I")
    for size, *words in q:
        buf.extend((size, *(ids[w] for w in words)))
    with (dest / "questions").open("wb") as f:
        buf.tofile(f)
    with (dest / "shapes").open("wb") as f:
        buf = array("I")
        for size, a, b, c, d, z in summaries(source, PILOT_TRAIN if pilot else None):
            buf.extend(
                (
                    size,
                    ids.get(a, 0),
                    ids.get(b, 0),
                    ids.get(c, 0),
                    ids.get(d, 0),
                    ids.get(z, 0),
                )
            )
            if len(buf) >= 1_000_000:
                buf.tofile(f)
                buf = array("I")
        buf.tofile(f)
    return len(q)


def description(labels: Index, p: int) -> str:
    """Decode a label using its representative position from the training source."""
    text = []
    while i := labels.text[p]:
        text.append(
            labels.spellings[labels.offsets[i] : labels.offsets[i + 1] - 1].decode()
        )
        p += 1
    if not text:
        raise ValueError("Empty training answer")
    return " ".join(text)


def vote(program: Path, labels: Path, root: Path) -> None:
    """Count answers in all training rows with the same projection."""
    subprocess.run(
        [
            program,
            root / "shapes",
            labels / "class",
            root / "questions",
            root / "choices",
        ],
        check=True,
    )


def compile_controls(root: Path) -> Path:
    """Compile a single-threaded counter."""
    program = root / "controls"
    subprocess.run(
        [
            "g++",
            "-std=c++20",
            "-O3",
            "-Wall",
            "-Wextra",
            "-Werror",
            Path(__file__).with_suffix(".cpp"),
            "-o",
            program,
        ],
        check=True,
    )
    return program


def issue(split: str, *, pilot: bool = False) -> None:
    """Read only paragraph projections and training labels before the decision."""
    base = location(split, pilot=pilot)
    labels = base / "index"
    target = base / "controls"
    target.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=target) as tmp:
        folder = Path(tmp)
        program = compile_controls(folder)
        n = inputs(
            DATA / "train.first.txt", DATA / f"{split}.first.txt", folder, pilot=pilot
        )
        vote(program, labels, folder)
        names = [f"{split}.control-{rule}.blank.tsv" for rule in RULES]
        index = Index(labels)
        data = (folder / "choices").read_bytes()
        if len(data) != n * ROW.size:
            raise ValueError("Incomplete votes")
        with ExitStack() as stack:
            streams = [
                stack.enter_context((folder / name).open("w", encoding="utf-8"))
                for name in names
            ]
            for i, entries in enumerate(ROW.iter_unpack(data)):
                for f, p in zip(streams, entries, strict=True):
                    f.write(f"{i}\t0\tend\t{description(index, p)}\n")
        for name in names:
            (folder / name).replace(target / name)
        print(n, "requests for each of", len(names), "baselines")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    issue(args.split, pilot=args.pilot)
