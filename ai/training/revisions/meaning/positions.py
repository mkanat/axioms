"""Find and number exchanges, using only spellings and their paragraph positions."""

from __future__ import annotations

import argparse
import subprocess
import sys
from collections import Counter
from pathlib import Path
from struct import Struct
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

HERE = Path(__file__).parent
PAIRS = ROOT / "revisions"
DATA = PAIRS / "meaning"
ROW = Struct("<9I")
LEXICAL = 1
EQUAL_OFFSET = 2
SOLE_CHANGE = 4
CAPITALS = 8
MANY = 16
DISTINCT = 32
UNEQUAL = 64
LOWER = 128
START = "\1"
END = "\2"


def build(name: str, folder: Path) -> Path:
    """Compile a local reader using the standard library."""
    target = folder / name
    with TemporaryDirectory(dir=folder) as temp:
        output = Path(temp) / "program"
        subprocess.run(
            [
                "g++",
                "-Wall",
                "-Wextra",
                "-Werror",
                "-O3",
                "-std=c++20",
                HERE / (name + ".cpp"),
                "-o",
                output,
            ],
            check=True,
        )
        output.replace(target)
    return target


def locate(split: str, folder: Path) -> None:
    """Record unique intervals even for spellings we will exclude, for verification."""
    folder.mkdir(parents=True, exist_ok=True)
    binary = build("extract", folder)
    with (
        (PAIRS / f"{split}.pairs.tsv").open("rb") as f,
        TemporaryDirectory(dir=folder) as temp,
    ):
        dest = Path(temp) / "windows"
        with dest.open("wb") as out:
            result = subprocess.run(
                [binary],
                stdin=f,
                stdout=out,
                stderr=subprocess.PIPE,
                text=True,
                check=True,
            )
        (folder / "scan").write_text(result.stderr, encoding="ascii")
        print(result.stderr, end="")
        dest.replace(folder / "windows")


class Window(NamedTuple):
    """The old and new occupants, their joint witnesses and four positions."""

    page: int
    revision: int
    old: int
    new: int
    before: int
    after: int
    left: int
    right: int
    x: str
    y: str
    l2: str
    l1: str
    r1: str
    r2: str

    @property
    def frames(self) -> tuple[str, str, str, str]:
        """The same exterior positions for X and Y."""
        return self.l2, self.l1, self.r1, self.r2

    @property
    def flags(self) -> int:
        """The spelling screen, distance to Start and isolation of the interval."""
        value = spelling(self.x, self.y)
        if not value:
            return 0
        if self.before == self.after:
            value |= EQUAL_OFFSET
        if self.left and self.right:
            value |= SOLE_CHANGE
        if self.x[0].isupper() and self.y[0].isupper():
            value |= CAPITALS
        if self.x.islower() and self.y.islower():
            value |= LOWER
        return value


def windows(folder: Path) -> Iterator[Window]:
    """Keep original casing and absolute paragraph addresses."""
    with (folder / "windows").open(encoding="utf-8") as stream:
        for line in stream:
            fields = line.removesuffix("\n").split("\t")
            yield Window._make((*map(int, fields[:8]), *fields[8:]))


def distinct(x: str, y: str) -> bool:
    """Impose a stronger separation on two already folded spellings."""
    u, v = x.replace(" ", ""), y.replace(" ", "")
    if min(len(u), len(v)) < 4 or set(x.split()).intersection(y.split()):
        return False
    return not any(u[i : i + 3] in v for i in range(len(u) - 2))


def spelling(x: str, y: str) -> int:
    """Leave no shared word in a pair. Reject dates and punctuation in the spans."""
    a, b = x.casefold(), y.casefold()
    if min(len(a), len(b)) < 2 or set(a.split()).intersection(b.split()):
        return 0
    if not all(
        word.isalpha() for word in (*x.split(), *y.split(), *a.split(), *b.split())
    ):
        return 0
    result = LEXICAL
    if " " in a or " " in b:
        result |= MANY
    if a.count(" ") != b.count(" "):
        result |= UNEQUAL
    if distinct(a, b):
        result |= DISTINCT
    return result


def keep(data: Iterable[Window], folder: Path) -> None:
    """Serialize only the observations needed for counting. No labels are available."""
    if sys.byteorder != "little":
        raise RuntimeError("Position counts need little-endian integers")
    centers: dict[str, int] = {"": 0}
    positions: dict[str, int] = {"": 0, START: 1, END: 2}
    totals: Counter[str] = Counter()
    with (folder / "edits").open("wb") as out:
        for line, row in enumerate(data):
            flags = row.flags
            if not flags:
                totals["excluded"] += 1
                continue
            x = centers.setdefault(row.x.casefold(), len(centers))
            y = centers.setdefault(row.y.casefold(), len(centers))
            sides = (
                positions.setdefault(s.casefold(), len(positions)) for s in row.frames
            )
            out.write(ROW.pack(row.page, x, y, *sides, flags, line))
            totals["kept"] += 1
            for name, bit in (
                ("fixed", EQUAL_OFFSET),
                ("only", SOLE_CHANGE),
                ("caps", CAPITALS),
                ("lower", LOWER),
                ("multiple", MANY),
                ("unequal", UNEQUAL),
                ("strict", DISTINCT),
            ):
                if flags & bit:
                    totals[name] += 1
    totals["centers"] = len(centers) - 1
    totals["outside"] = len(positions) - 1
    for filename, mapping in (("centers", centers), ("sides", positions)):
        with (folder / filename).open("w", encoding="utf-8") as out:
            for term in mapping:
                print(term, file=out)
    table = "".join(f"{key} {n}\n" for key, n in sorted(totals.items()))
    (folder / "observed").write_text(table, encoding="utf-8")
    print(table, end="")


def inventory(split: str) -> None:
    """Record the vocabulary and flags in the same order as initial encounters."""
    folder = DATA / split
    with TemporaryDirectory(dir=folder) as temp:
        work = Path(temp)
        keep(windows(folder), work)
        for file in work.iterdir():
            Path(file).replace(folder / file.name)


def main() -> None:
    """Perform development or training extraction."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("find", "count"))
    parser.add_argument("split", choices=("dev", "train"))
    args = parser.parse_args()
    if args.step == "find":
        locate(args.split, DATA / args.split)
    else:
        inventory(args.split)


if __name__ == "__main__":
    main()
