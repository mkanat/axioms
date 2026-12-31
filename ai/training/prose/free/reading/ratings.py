"""Validate anonymous reader records and bind them to the regenerated displays."""

from __future__ import annotations

import re
from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.free.reading.checks import CHECKS

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.free.reading.checks import Display, Probe
    from ai.training.prose.free.reading.packets import Book

SCALE = ("012", "012", "CUSN", "01")
CODE = re.compile("".join(f"[{options}]" for options in SCALE))
type Pair = tuple[str, str]


class Ratings(NamedTuple):
    """Two independent ratings per display and separate grading checks."""

    judgments: dict[Display, Pair]
    checks: list[tuple[Probe, str]]


def parse(text: str, size: int) -> list[str]:
    """Require complete, ordered rows with one grade in each field."""
    lines = text.splitlines()
    if len(lines) != size:
        raise ValueError(f"{len(lines)} rows, expected {size}")
    result = []
    for i, line in enumerate(lines, 1):
        ordinal, _, code = line.partition("\t")
        if ordinal != str(i) or not CODE.fullmatch(code):
            raise ValueError(f"Malformed row {i}")
        result.append(code)
    return result


def check_fixed(code: str, view: Display, row: int) -> None:
    """Require exactly the rubric's fixed fields for an empty continuation."""
    if not view.candidate:
        expected = code[0] + "1N0" if view.close == "end" else "00N0"
        if code != expected:
            raise ValueError(f"Incorrect fixed fields on row {row}")


def archive(book: Book, directory: Path) -> str:
    """Bind every packet, with all controls, before revealing any results."""
    lines = [f"assignment\t{book.digest()}"]
    for p in book.packets:
        path = directory / f"{p.name}.tsv"
        grades = parse(path.read_text(encoding="ascii"), len(p.views))
        for i, (v, code) in enumerate(zip(p.views, grades, strict=True), 1):
            check_fixed(code, v, i)
        lines.append(f"{p.name}\t{p.digest()}\t{' '.join(grades)}")
    return "\n".join(lines) + "\n"


def recover(book: Book, text: str) -> Ratings:
    """Check all content hashes and ordinals before reading the grades."""
    lines = text.splitlines()
    if not lines or lines[0] != f"assignment\t{book.digest()}":
        raise ValueError("Changed article draw, exposures or answers")
    checks = []
    sentinels = {c.display: c for c in CHECKS}
    mapping: dict[Display, list[str]] = defaultdict(list)
    for p, line in zip(book.packets, lines[1:], strict=True):
        name, digest, grades = line.split("\t")
        if name != p.name or digest != p.digest():
            raise ValueError(("Reader packet mismatch", p.name))
        for i, (v, code) in enumerate(zip(p.views, grades.split(" "), strict=True), 1):
            if not CODE.fullmatch(code):
                raise ValueError(("Invalid mark", name))
            check_fixed(code, v, i)
            if v in sentinels:
                checks.append((sentinels[v], code))
            else:
                mapping[v].append(code)
    if mapping.keys() != set(book.views.values()) or any(
        len(g) != 2 for g in mapping.values()
    ):
        raise ValueError("Incomplete double reading")
    return Ratings({v: (codes[0], codes[1]) for v, codes in mapping.items()}, checks)
