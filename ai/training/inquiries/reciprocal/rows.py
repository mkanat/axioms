"""Write two aligned records from each observed question and its answer."""

from __future__ import annotations

import argparse
import json
import subprocess
from array import array
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.inquiries.data import ROOT, training
from ai.training.inquiries.issue import check_input, digest
from ai.training.inquiries.reciprocal.axis import END, FIRST, START, UNKNOWN, Origin

if TYPE_CHECKING:
    from collections.abc import Iterable

    from ai.training.inquiries.data import Example, Words

HERE = Path(__file__).resolve().parent
HOME = ROOT / "reciprocal"
STORE = HOME / "training"
NAMES = ("symbols.json", "rows", "starts")
SOURCE = ROOT / "train" / "examples.jsonl"


class Vocabulary(NamedTuple):
    """Case-insensitive comparison with a separate original spelling for display."""

    ids: dict[str, int]
    spelling: Words

    def label(self, x: str) -> int:
        """Give absent spellings a code that cannot match any teaching position."""
        return self.ids.get(x.casefold(), UNKNOWN)

    @classmethod
    def read(cls, folder: Path) -> Vocabulary:
        """Load a stored table of words."""
        a, b = json.loads((folder / NAMES[0]).read_text(encoding="utf-8"))
        return cls(a, tuple(b))


def teach(folder: Path, examples: Iterable[Example]) -> None:
    """Fold spellings and keep each answer-relative displacement label distinct."""
    folder.mkdir(exist_ok=True, parents=True)
    symbols: dict[str, int] = {}
    surface: dict[str, int] = {"": 0}
    addresses = array("I", [0])
    if addresses.itemsize != 4:
        raise ValueError("Require 32-bit unsigned integers")
    with (folder / NAMES[1]).open("wb") as stream:
        for (p, q), a in examples:
            row = array("I", [START, START, 0])
            positions = Origin.around(p, a).marks(q)
            for x, m in zip(q, positions, strict=True):
                word = symbols.setdefault(x.casefold(), len(symbols) + FIRST)
                written = surface.setdefault(x, len(surface))
                row.extend((word, m or word, written))
            row.extend((END, END, 0))
            row.tofile(stream)
            addresses.append(addresses[-1] + len(q) + 2)
    if len(addresses) < 2:
        raise ValueError("No training rows")
    with (folder / NAMES[2]).open("wb") as stream:
        addresses.tofile(stream)
    with (folder / NAMES[0]).open("w", encoding="utf-8") as stream:
        json.dump([symbols, list(surface)], stream, ensure_ascii=False)


def compile_sites(folder: Path) -> Path:
    """Compile one small line-oriented lookup program."""
    folder.mkdir(exist_ok=True, parents=True)
    source = HERE / "sites.cpp"
    output = folder / ("sites-" + digest(source)[:16])
    if not output.exists():
        with TemporaryDirectory(dir=folder) as tmp:
            binary = Path(tmp) / "lookup"
            subprocess.run(
                [
                    "g++",
                    "-O3",
                    "-std=c++20",
                    "-Wall",
                    "-Wextra",
                    "-Werror",
                    source,
                    "-o",
                    binary,
                ],
                check=True,
            )
            binary.replace(output)
    return output


def record(folder: Path) -> str:
    """Bind the teaching record and all derived files to their builder."""
    paths = [SOURCE, HERE / "axis.py", HERE / "rows.py", *(folder / n for n in NAMES)]
    return "".join(f"{digest(path)}  {path}\n" for path in paths)


def verify(folder: Path = STORE) -> None:
    """Check all rows before giving them to a writer."""
    check_input(SOURCE)
    if record(folder) != (folder / "built.sha256").read_text(encoding="utf-8"):
        raise ValueError(
            "Rebuild the question records with python3 -m ai.training.inquiries.reciprocal.rows"
        )


def build() -> None:
    """Use only the shared example API at training time."""
    STORE.mkdir(parents=True, exist_ok=True)
    check_input(SOURCE)
    with TemporaryDirectory(dir=STORE) as tmp:
        stage = Path(tmp)
        teach(stage, training())
        for name in NAMES:
            (stage / name).replace(STORE / name)
        stamp = stage / "built.sha256"
        stamp.write_text(record(STORE), encoding="utf-8")
        stamp.replace(STORE / stamp.name)
    verify()
    compile_sites(STORE)
    print(f"{(STORE / 'starts').stat().st_size // 4 - 1:,} questions")


if __name__ == "__main__":
    argparse.ArgumentParser(description=__doc__).parse_args()
    build()
