"""Encode independently ordered paragraphs. Keep row keys in a different folder."""

from __future__ import annotations

import argparse
import hashlib
import subprocess
import sys
from array import array
from itertools import islice
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.prepare import ROOT

if TYPE_CHECKING:
    from collections.abc import Iterable

DATA = ROOT / "simple"
HERE = Path(__file__).parent
WORK = DATA / "align"
PARTS = ("train", "calibrate", "dev", "reserve", "test")
COHORTS = ("same", "different")
LANGS = ("en", "simple")
MAX = 96
MASS = 2**22
HIDDEN = 1 << 22
DIGIT = 1 << 23
UPPER = 1 << 24


class Name(NamedTuple):
    """The scoring identity of one row in a shuffled pile."""

    part: str
    cohort: str
    row: int


def lines(data: Path, key: str, language: str) -> Iterable[tuple[Name, bytes]]:
    """Read one language at a time, preserving missing openings."""
    for part in ("train",) if key == "train" else ("train", key):
        for cohort in COHORTS:
            base = data if cohort == "same" else data / cohort
            with (base / f"{part}.{language}.txt").open("rb") as f:
                for i, b in enumerate(f):
                    yield Name(part, cohort, i), b.removesuffix(b"\n")


def encode(word: str, excluded: set[str], ids: dict[str, int]) -> int:
    """Keep the original position of punctuation but never use it as a match."""
    if not word or not any(c.isalnum() for c in word):
        return 0
    t = word.casefold()
    number = ids.setdefault(t, len(ids) + 1)
    if number >= MASS:
        raise ValueError("Too many spellings for the packed index")
    if t not in excluded and word.isalpha() and word.islower():
        number |= HIDDEN
    if any(c.isdigit() for c in word):
        number |= DIGIT
    if any(c.isupper() for c in word):
        number |= UPPER
    return number


def row(b: bytes, ids: dict[str, int]) -> array[int]:
    """Token positions 0..95. Discard later positions before assigning numbers."""
    words = list(islice(b.decode("utf-8").split(" "), MAX)) if b else []
    start = {w.casefold() for w in words[:4]}
    return array("I", [len(words), *(encode(w, start, ids) for w in words)])


def order(language: str, number: int, seed: int) -> bytes:
    """Make two unrelated, deterministic orderings of the input rows."""
    return hashlib.sha256(f"unpair/{language}/{seed}/{number}".encode("ascii")).digest()


def write_side(
    rows: Iterable[tuple[Name, bytes]],
    ids: dict[str, int],
    base: Path,
    language: str,
    seed: int,
) -> None:
    """Only the lengths and positions go into the public stream."""
    source = list(rows)
    indices = sorted(range(len(source)), key=lambda i: order(language, i, seed))
    with (
        (base / "public" / language).open("wb") as out,
        (base / "key" / language).open("w", encoding="utf-8") as index,
    ):
        for i in indices:
            name, content = source[i]
            print(*name, sep="\t", file=index)
            row(content, ids).tofile(out)


def prepare(part: str, data: Path = DATA, work: Path = WORK, seed: int = 0) -> Path:
    """Training alternatives occur on both sides of every later trial."""
    if part not in PARTS or sys.byteorder != "little" or array("I").itemsize != 4:
        raise ValueError(
            "Expected a named split and little-endian, four-byte positions"
        )
    folder = work / part
    ids: dict[str, int] = {}
    for name in ("key", "public", "out"):
        (folder / name).mkdir(parents=True, exist_ok=True)
    for lang in LANGS:
        write_side(lines(data, part, lang), ids, folder, lang, seed)
    with (folder / "key" / "words").open("w", encoding="utf-8") as out:
        for t in ids:
            print(t, file=out)
    return folder


def compile_program(name: str, work: Path = WORK) -> Path:
    """Build in private temporary space before publishing."""
    work.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=work) as d:
        binary = Path(d) / name
        subprocess.run(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-Werror",
                "-Wall",
                "-Wextra",
                HERE / (name + ".cpp"),
                "-o",
                binary,
            ],
            check=True,
        )
        return binary.replace(work / name)


def write(folder: Path, program: Path) -> None:
    """Give the aligner only the two unpaired paragraph files."""
    with TemporaryDirectory(dir=folder) as d:
        temp = Path(d)
        subprocess.run([program, folder / "public", temp], check=True)
        for p in temp.iterdir():
            p.replace(folder / "out" / p.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=PARTS)
    parser.add_argument(
        "--prepared", action="store_true", help="Reuse blinded paragraphs"
    )
    args = parser.parse_args()
    location = WORK / args.part if args.prepared else prepare(args.part)
    write(location, compile_program("match"))
