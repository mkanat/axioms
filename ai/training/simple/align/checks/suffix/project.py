"""Remove opening positions and separately change which suffix words survive."""

from __future__ import annotations

import argparse
import hashlib
import struct
from typing import TYPE_CHECKING

from ai.training.simple.align import ledger, prepare
from ai.training.simple.align.checks.spelling import SIDES, Source
from ai.training.simple.align.checks.verify import DATA, MASKS

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.simple.align.checks.spelling import Words

type Tally = tuple[int, int, int]
WORD = prepare.HIDDEN - 1


def project(raw: Words, numbers: tuple[int, ...]) -> tuple[list[int], Tally]:
    """Keep spelling IDs, leaving every deleted position explicitly empty."""
    start = {x.casefold() for x in raw[:4]}
    retained = []
    opening = restricted = repeated = 0
    for j, (text, encoded) in enumerate(zip(raw, numbers, strict=True)):
        lexical = bool(encoded & WORD)
        if lexical != any(c.isalnum() for c in text):
            raise ValueError("Spelling eligibility differs from original data")
        lower = text.islower() and text.isalpha()
        if bool(encoded & prepare.HIDDEN) != (lower and text.casefold() not in start):
            raise ValueError("Unexpected original mask")
        if j < 4:
            opening += lexical
            retained.append(0)
        elif lower:
            repeated += not (encoded & prepare.HIDDEN)
            retained.append(encoded | prepare.HIDDEN)
        else:
            restricted += lexical
            retained.append(encoded)
    return retained, (opening, restricted, repeated)


def write_side(input_path: Path, folder: Path, source: Source) -> None:
    """Read one edition alone, with raw words in the original blinded order."""
    with (
        input_path.open("rb") as prior,
        (folder / "public" / source.side).open("wb") as out,
        (folder / "changes" / source.side).open("wb") as tallies,
    ):
        for i in range(len(source.lines)):
            (size,) = struct.unpack("<I", prior.read(4))
            if size > prepare.MAX:
                raise ValueError("Too many positions")
            numbers = struct.unpack(f"<{size}I", prior.read(4 * size))
            altered, counts = project(source.question(i), numbers)
            out.write(struct.pack(f"<{size + 1}I", size, *altered))
            tallies.write(bytes(counts))
        if prior.read(1):
            raise ValueError("Too many original paragraphs")


def manifest(folder: Path) -> str:
    """Record a portable checksum for each observation and each prediction."""
    files = [f"{name}/{side}" for name in ("public", "changes") for side in SIDES]
    files.extend(f"out/{mask}.{side}" for mask in MASKS for side in SIDES)
    result = []
    for name in files:
        with (folder / name).open("rb") as data:
            digest = hashlib.file_digest(data, "sha256").hexdigest()
        result.append(f"{digest}  {name}\n")
    return "".join(result)


def predict(part: str, data: Path = DATA, *, binary: Path | None = None) -> Path:
    """Run the unchanged search on the two replacement projections and seal them."""
    base = data / "align"
    folder = base / "checks" / "suffix" / part
    if part not in prepare.PARTS:
        raise ValueError("Unknown split")
    for name in ("public", "changes", "out"):
        (folder / name).mkdir(parents=True, exist_ok=True)
    for side in SIDES:
        write_side(base / part / "public" / side, folder, Source(data, part, side))
    executable = binary or prepare.compile_program("match", folder)
    prepare.write(folder, executable)
    for mask in MASKS:
        ledger.seal(folder, mask)
    (folder / "sealed.sha256").write_text(manifest(folder), encoding="ascii")
    return folder


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=prepare.PARTS)
    predict(parser.parse_args().part)
