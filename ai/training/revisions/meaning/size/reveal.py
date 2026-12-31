"""Keep every known exchange and its frequency while revealing exterior words by page."""

from __future__ import annotations

from array import array
from itertools import chain
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.revisions.meaning.positions import ROW
from ai.training.revisions.meaning.size.run import (
    DEV,
    DIR,
    TRAIN,
    Inventory,
    Replay,
    Sample,
    samples,
)

if TYPE_CHECKING:
    from collections.abc import Iterator

NONE = Sample(0, 0)
ALL = Sample(0, 300)


def draws() -> Iterator[Sample]:
    """Include no pages and all pages as endpoint checks."""
    yield from chain((NONE,), samples(), (ALL,))


def mask(data: Inventory, draw: Sample, path: Path) -> int:
    """Keep page, both terms, flags and original order for every pair."""
    if ROW.size != 36 or len(data.rows) != len(data.labels) * ROW.size:
        raise ValueError("Unexpected exchange record")
    allowed = draw.buckets
    blank = bytes(16)
    rows = bytearray(data.rows)
    n = 0
    for i, group in enumerate(data.labels):
        if group in allowed:
            n += 1
        else:
            start = ROW.size * i + 12
            rows[start : start + 16] = blank
    path.write_bytes(rows)
    return n


def main() -> None:
    """Issue the original prompts from a fixed full inventory and check both endpoints."""
    full = array("Q", (DIR / "full.pairs").read_bytes())
    data = Inventory(TRAIN)
    with TemporaryDirectory(dir=DIR) as tmp, data.rows:
        work = Path(tmp)
        folder = work / "fixed"
        folder.mkdir()
        for name in ("centers", "arcs"):
            (folder / name).symlink_to((TRAIN / name).resolve())
        replay = Replay(work, folder, DEV / "questions")
        for draw in draws():
            n = mask(data, draw, folder / "edits")
            path = DIR / (draw.name + ".visible")
            if full != replay.run(folder, path):
                raise ValueError("Lost alternatives")
            if draw == ALL and path.read_bytes() != (DIR / "full").read_bytes():
                raise ValueError("Full visibility changed a decision")
            print(draw.name, sum(data.totals[i] for i in draw.buckets), n, flush=True)


if __name__ == "__main__":
    main()
