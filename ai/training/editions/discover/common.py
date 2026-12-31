"""Keep passages in an independent spelling order for each edition."""

from __future__ import annotations

import subprocess
import tempfile
from functools import cache
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.corpus.editions.lookup import DEST, EDITIONS
from ai.training.corpus.prepare import number

if TYPE_CHECKING:
    from collections.abc import Iterable

type Words = tuple[str, ...]
type Pair = tuple[str, str]
type Positions = tuple[tuple[int, int], ...]

HERE = Path(__file__).parent
OUT = DEST / "discover"
PRIMARY = "bbe-ylt"
CONTROL = ("bbe-bsb", "bsb-asv", "dby-bbe", "asv-web")
PAIRS = (PRIMARY, *CONTROL)
INDIRECT = (
    *(
        f"{kind}_{rule}"
        for kind in ("edge", "gap")
        for rule in (
            "swap",
            "distinct",
            "via",
            "twice",
            "novel",
            "other",
            "same_n",
            "direct",
        )
    ),
    "topic_via",
    "topic_twice",
)
MASS = tuple(
    f"{method}_{added}mass"
    for method in ("ends", "raw")
    for added in ("", "more_", "new_")
)
POSITION = ("single", "single_compete", "gap_compete", "flip")
MORE = (
    *POSITION,
    *MASS,
    *INDIRECT,
    "different",
    "edge_either",
    "edge_close",
    "topic_either",
    "topic_close",
    "gap_either",
    "gap_close",
)
FULL = (
    *MORE,
    "length",
    "words",
    "narrow",
    "order",
    "literal",
    "mirror",
    "letters",
    "flank",
    "topic",
    "gap",
    "edge",
    "opposite",
    "equal",
    "point",
    "rotate",
    "reflected",
    "unused",
    "divide",
    "again",
    "third",
)
REDUCED = (
    "length",
    "literal",
    "letters",
    "topic",
    "gap",
    "edge",
    "rotate",
    "again",
    "topic_either",
    "gap_either",
    "edge_either",
    "gap_swap",
    "edge_distinct",
)
MASKED = (
    *MORE,
    "length",
    "literal",
    "letters",
    "flank",
    "topic",
    "gap",
    "edge",
    "opposite",
    "equal",
    "point",
    "rotate",
    "reflected",
    "unused",
    "divide",
    "again",
    "third",
)


def pair(key: str) -> Pair:
    """Require two different, known names."""
    a, b = key.split("-")
    if a == b or a not in EDITIONS or b not in EDITIONS:
        raise ValueError(f"Unknown editions {key}")
    return a, b


def rules(key: str, panel: str) -> tuple[str, ...]:
    """Use all the controls on the primary comparison."""
    if key != PRIMARY:
        return REDUCED
    return FULL if panel == "full" else MASKED


def panels(key: str) -> tuple[str, ...]:
    """Assign spelling halves in both directions in the primary comparison."""
    if key == PRIMARY:
        return ("full", "even", "odd")
    return ("full", "even")


def compile_study(name: str, out: Path = OUT) -> Path:
    """Build a standalone C++20 executable."""
    out.mkdir(parents=True, exist_ok=True)
    path = out / name
    with tempfile.TemporaryDirectory(dir=out) as directory:
        program = Path(directory) / name
        subprocess.run(
            [
                "g++",
                "-O3",
                "-std=c++20",
                "-Wall",
                "-Wextra",
                "-Werror",
                HERE / f"{name}.cpp",
                "-o",
                program,
            ],
            check=True,
        )
        program.replace(path)
    return path


@cache
def half(word: str) -> int:
    """Assign a spelling to one side, independent of the words around it."""
    return number(f"editions-discover-0 {word}") % 2


def project(tokens: Iterable[str], panel: str, side: int) -> Words:
    """Discard punctuation and the other half without marking deleted positions."""
    words = (w for raw in tokens if (w := raw.casefold()).isalpha())
    if panel == "full":
        return tuple(words)
    if panel not in {"even", "odd"} or side not in {0, 1}:
        raise ValueError("Unsupported projection")
    keep = int(panel == "odd") ^ side
    return tuple(w for w in words if half(w) == keep)


def lines(source: Path, panel: str, side: int) -> list[Words]:
    """Read a single edition. No second edition or references are required."""
    with source.open(encoding="utf-8") as f:
        return [project(s.split(), panel, side) for s in f]


def independent(source: Path, output: Path, panel: str = "full", side: int = 0) -> None:
    """Remove the source order before any position comparison."""
    content = sorted(lines(source, panel, side))
    with output.open("w", encoding="utf-8") as f:
        for text in content:
            print(*text, file=f)


def source(path: Path, key: str) -> tuple[list[Words], list[Words]]:
    """Read the two independent text orders."""
    a, b = pair(key)
    return lines(path / f"{a}.txt", "full", 0), lines(path / f"{b}.txt", "full", 1)
