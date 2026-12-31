"""Read writer receipts as unsigned positions. Zero stands for an absent vote."""

from __future__ import annotations

import struct
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.mobility.transfer.run import METHODS

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

AWAY = 1 << 31
MISSING = (1 << 32) - 1
DETAIL = (
    "width",
    "base_count",
    "base_support",
    "link",
    "kept",
    "right",
    "n",
    "support",
    "backed",
    "gap_count",
    "gap_support",
    "other_pages",
    "independent",
    "first_link",
    "second_link",
)
ROW = struct.Struct(f"<{len(METHODS) + len(DETAIL)}I")


class Receipt(NamedTuple):
    """Positions before the next word and counts for the main proposals."""

    positions: dict[str, int]
    fields: dict[str, int]


def receipts(folder: Path) -> Iterator[Receipt]:
    """Read every decision in the order of its prefix."""
    with (folder / "answers").open("rb") as f:
        while chunk := f.read(ROW.size * 4096):
            for values in ROW.iter_unpack(chunk):
                yield Receipt(
                    dict(zip(METHODS, values[: len(METHODS)], strict=True)),
                    dict(zip(DETAIL, values[len(METHODS) :], strict=True)),
                )


def words(root: Path) -> list[str]:
    """Return training words by ID with an explicit token for End."""
    with (root / "words").open(encoding="utf-8") as f:
        return ["[End]", *(w.rstrip("\n") for w in f)]


def follow(root: Path, side: str, lexicon: list[str], site: int) -> list[str]:
    """Replay one answer directly from the indexed paragraph, stopping at End."""
    if not site:
        return []
    if site & AWAY:
        side = "en" if side == "simple" else "simple"
    with (root / f"{side}.text").open("rb") as f:
        f.seek(4 * ((site & ~AWAY) + 1))
        result: list[str] = []
        for (token,) in struct.iter_unpack("<I", f.read(24)):
            result.append(lexicon[int(token)])
            if not token:
                break
    return result
