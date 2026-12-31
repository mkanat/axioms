"""Independently replay all offers in the pilot, including the reason for each choice."""

from __future__ import annotations

import struct
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.prose.combined.agreement.live import SOURCES, choose
from ai.training.prose.live.check import WORK, numbering, read
from ai.training.prose.live.engine import Reader, short

AREA = WORK / "combined" / "agreement"

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator

    from ai.training.prose.live.names import Words


def openings(remap: Callable[[int], int]) -> Iterator[tuple[tuple[Words, ...], Words]]:
    """Supply visible paragraphs only, in original order."""
    source = WORK / "dev"
    pages = read(source / "pages")
    text = read(source / "text")
    starts = read(source / "starts")
    prior: tuple[Words, ...] = ()
    for r in range(len(starts) - 1):
        if not r or pages[r - 1] != pages[r]:
            prior = ()
        row = tuple(map(remap, text[starts[r] : starts[r + 1] - 1]))
        for k in range(1, len(row) + 1):
            yield prior, row[:k]
        prior = (*prior, row)


def check() -> None:
    """Recompute every decision on the visible paragraph, with shuffled unknown IDs."""
    counts: Counter[tuple[str, str]] = Counter()
    with Reader(pilot=True) as reader:
        remap = numbering(reader.names)
        answers = {
            name: {
                n: short(tuple(map(remap, ids)))
                for n, *ids in struct.iter_unpack(
                    "<7I", (AREA / f"dev.{name}").read_bytes()
                )
            }
            for name in ("next", "six")
        }
        signs = {k: (AREA / f"dev.{k}.actions").read_bytes() for k in answers}
        n = 0
        for prior, prefix in openings(remap):
            e = reader.inspect(prefix)
            for name, deltas in answers.items():
                s = "_col" if name == "next" else ""
                v, action = choose(reader, e, prior, "corroborate" + s)
                expected = deltas.pop(n, reader.literal(e, "one" + s).reply)
                reason = SOURCES[signs[name][n]]
                if v.reply != expected or action != reason:
                    raise ValueError((name, n, v, action, expected, reason))
                counts[(name, action)] += 1
            n += 1
        if any(answers.values()) or any(len(a) != n for a in signs.values()):
            raise ValueError("Surplus decisions")
    print(n, counts)


if __name__ == "__main__":
    check()
