"""Recompute the pilot and verify all recorded joint witnesses and cell readings."""

from __future__ import annotations

import argparse
from array import array
from struct import Struct
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.prose.overlap.audit import STEP, UNAVAILABLE, numbers
from ai.training.prose.overlap.collections.report import ACROSS, CROSS_CELLS, INSIDE
from ai.training.prose.overlap.collections.run import CROSS, GROUP, LINK, WITNESS
from ai.training.prose.overlap.pairs.audit import read
from ai.training.prose.overlap.pairs.prepare import SIX

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.overlap.collections.report import Layout


OFFSETS = [(m, d) for d in range(2, 6) for m in range(1, d)]
BITS = Struct("<Q")
type Table = dict[tuple[int, ...], int]


def replay(training: Path, work: Path) -> None:
    """Compute first witnesses independently for every requested pilot cell."""
    text = numbers(training)
    expected = {row[:3]: [0] * 10 for row in read(WITNESS, work / "witnesses")}
    for i in range(2, len(text) - 2):
        if not text[i]:
            continue
        for q, (m, d) in enumerate(OFFSETS):
            if i + d >= len(text) or 0 in text[i + 1 : i + d + 1]:
                break
            record = expected.get((text[i], text[i + m], text[i + d]))
            if record is not None and not record[q]:
                record[q] = i
    for row in read(WITNESS, work / "witnesses"):
        if list(row[3:]) != expected[row[:3]]:
            raise ValueError("First joint witness disagrees")
    print("pilot ordered triples replayed", len(expected))


def confirm(training: Path, work: Path) -> None:
    """Revisit every positive training position and check intervening Ends."""
    n = training.stat().st_size // 4
    bins = [array("Q") for _ in range(0, n, STEP)]
    records = numbers(work / "witnesses")
    for row in range(0, len(records), 13):
        for q, pos in enumerate(records[row + 3 : row + 13]):
            if pos:
                bins[pos // STEP].append((pos << 32) | (row + 3 + q))
    with training.open("rb") as stream:
        for i, group in enumerate(bins):
            if not group:
                continue
            lo = i * STEP
            stream.seek(4 * lo)
            text = memoryview(stream.read(4 * (STEP + 5))).cast("I")
            for item in group:
                pos, offset = (item >> 32) - lo, item & UNAVAILABLE
                row = offset - offset % 13
                m, d = OFFSETS[offset - row - 3]
                if 0 in text[pos : pos + d + 1] or (
                    text[pos],
                    text[pos + m],
                    text[pos + d],
                ) != tuple(records[row : row + 3]):
                    raise ValueError("Incorrect simultaneous witness")
    print("positive cells re-read", sum(map(len, bins)))


def restore(work: Path) -> Table:
    """Put each ordered triple in a separate table keyed by the three IDs."""
    observed: Table = {}
    for row in read(WITNESS, work / "witnesses"):
        if row[:3] in observed:
            raise ValueError("Repeated observation key")
        observed[row[:3]] = sum(1 << k for k, p in enumerate(row[3:]) if p)
    return observed


def verify_cells(
    words: Path,
    records: Struct,
    masks: tuple[int, ...] | memoryview[int],
    layout: Layout,
    table: Table,
) -> int:
    """Check the position, orientation and presence bits of every requested set."""
    shape = [
        (a, b, c, 1 << OFFSETS.index((b - a, c - a))) for a, b, c in layout.triples
    ]
    n = 0
    for row, mask in zip(read(records, words), masks, strict=True):
        expected = 0
        for i, (a, b, c, bit) in enumerate(shape):
            if table[(row[a], row[b], row[c])] & bit:
                expected |= 1 << i
        if mask != expected:
            raise ValueError("Cell not read from its three-position set")
        n += 1
    return n


def literal(work: Path, path: Path) -> None:
    """Check every original contiguous triple with independent suffix widths."""
    widths = numbers(path / "one.widths")
    cells = numbers(work / "orders.cells")
    start = 0
    tally = 0
    for i, _, _, n in read(GROUP, work / "groups"):
        for bit, (a, _, c) in enumerate(INSIDE.triples):
            if c - a == 2:
                if bool(cells[start] & (1 << bit)) != (widths[7 * i + c + 1] >= 3):
                    raise ValueError("Contiguous interior witness disagrees")
                tally += 1
        start += n
    swaps = read(CROSS_CELLS, work / "cross.cells")
    for (k, i, j, *_), masks in zip(read(LINK, work / "links"), swaps, strict=True):
        for x, (cut, mask) in enumerate(zip((i, j, j, i), masks, strict=True)):
            for bit, (a, _, c) in enumerate(ACROSS.triples):
                if c - a == 2 and (x < 2 or k >= 5 - a):
                    if bool(mask & (1 << bit)) != (widths[7 * cut + c - 4] >= 3):
                        raise ValueError("Contiguous crossing witness disagrees")
                    tally += 1
    print("literal comparisons", tally)


def audit(root: Path, split: str, *, pilot: bool, widths: bool) -> None:
    """Audit complete saved results independently of scoring."""
    base = root / "prose" / "overlap"
    work = base / "collections" / split
    train = root / "links" / "index" / "text"
    if widths:
        literal(work, base / "pairs" / split)
        return
    if pilot:
        replay(train, work)
    confirm(train, work)
    table = restore(work)
    n = verify_cells(
        work / "orders", SIX, numbers(work / "orders.cells"), INSIDE, table
    )
    swapped = tuple(row[0] for row in read(BITS, work / "cross.cells"))
    m = verify_cells(work / "cross", CROSS, swapped, ACROSS, table)
    print("orders verified", n, "crossings verified", m)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--literal", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("The pilot includes only development pages")
    base_path = ROOT / "prose" / "pilot" if args.pilot else ROOT
    audit(base_path, args.split, pilot=args.pilot, widths=args.literal)
