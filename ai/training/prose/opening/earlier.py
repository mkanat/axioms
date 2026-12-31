"""Verify every transported decision on the 2023 development introductions."""

from __future__ import annotations

import csv
from struct import Struct
from typing import TYPE_CHECKING

from ai.training.prose.opening.ledger import (
    DATA,
    EARLIER,
    FRAME,
    SITE,
    Matrix,
    Text,
    decisions,
    mapped,
)
from ai.training.recurrence.survey import DIRECTORY

if TYPE_CHECKING:
    from ai.training.prose.opening.ledger import Vote

OUT = DATA / "earlier"
RAW = DIRECTORY / "encyclopedia"
EXACT = DIRECTORY / "structure"
PRIOR = Struct("<4I")


def check_frames(m: Matrix, earlier: memoryview[int]) -> list[int]:
    """Verify every training site, including nonreturning witnesses."""
    frames = []
    size = 0
    with (RAW / "frames").open(encoding="ascii") as f:
        for i, frame in enumerate(FRAME.iter_unpack(m.frames)):
            if frame[5]:
                continue
            frames.append(i)
            *key, start, n, returns = map(int, next(f).split())
            if tuple(key) != frame[:5] or start != size:
                raise ValueError(("Frame", i))
            total = 0
            begin, amount = frame[-2:]
            for row, q, w, h, tier, _ in SITE.iter_unpack(
                m.sites[begin * SITE.size : (begin + amount) * SITE.size]
            ):
                if tier:
                    continue
                event = PRIOR.unpack_from(earlier, size * PRIOR.size)
                if (row, q, w, h) != event:
                    raise ValueError(("Training site", size))
                total += h < 6
                size += 1
            if size != start + n or total != returns:
                raise ValueError(("Support", i))
        if next(f, "") or size * PRIOR.size != len(earlier):
            raise ValueError("Unused training rows")
    print("frames", len(frames))
    print("sites", size)
    return frames


def run() -> None:
    """Compare counts, literal and symbolic choices, ties, sources and replies."""
    m = Matrix(OUT)
    prior = mapped(RAW / "sites")
    frame = check_frames(m, prior)
    train = Text(EARLIER / "links" / "index")
    dev = Text(EARLIER / "prose" / "dev")

    def vote(v: Vote, raw: str) -> bool:
        n, tie, j, h = map(int, raw.split())
        donor = m.site(v.index)
        return (n, tie, h) == (v.votes, v.tie, donor.step) and PRIOR.unpack_from(
            prior, j * PRIOR.size
        ) == donor[:4]

    count = 0
    with (
        (EXACT / "dev.exact.tsv").open(encoding="utf-8") as f,
        (RAW / "dev.tsv").open(encoding="utf-8") as g,
    ):
        for d, a, b in zip(
            decisions(OUT / "dev.votes"),
            csv.DictReader(f, delimiter="\t"),
            csv.DictReader(g, delimiter="\t"),
            strict=True,
        ):
            p = dev.row(d.row, d.cut)
            old = (
                int(a["row"]),
                int(a["cut"]),
                frame[int(a["frame"])],
                int(a["w"]),
                int(a["b"]),
                int(a["c"]),
                int(a["exact"]),
                int(a["matched"]),
            )
            if (
                d.row,
                d.cut,
                d.frame,
                d.width,
                d.left,
                d.right,
                d.exact,
                d.length,
            ) != old:
                raise ValueError(("Alignment", d.number))
            if d.number != dev.starts[d.row] + d.cut - 3 - d.row or (
                a["row"],
                a["cut"],
            ) != (b["row"], b["cut"]):
                raise ValueError(("Request", d.number))
            if (
                d.original
                != tuple(int(a["pool_" + k]) for k in ("sites", "pages", "repeats"))
                or d.retained != tuple(int(a[k]) for k in ("sites", "pages", "repeats"))
                or d.repeats != d.original.returns
            ):
                raise ValueError(("Counts", d.number))
            if (
                PRIOR.unpack_from(prior, int(a["first"]) * PRIOR.size)
                != m.site(d.first)[:4]
            ):
                raise ValueError(("First", d.number))
            for v, k, entry, move in (
                (d.earlier, "move", b, True),
                (d.literal, "literal", a, False),
                (d.column, "column", a, False),
                (d.move, "move", a, True),
                (d.step, "step", a, True),
            ):
                if not vote(v, entry[k + "_vote"]):
                    raise ValueError(("Vote", d.number, k))
                donor = m.site(v.index)
                if donor.answer(train, p, d.width if move else 0) != tuple(
                    map(int, entry[k].split())
                ):
                    raise ValueError(("Decision", d.number, k))
                if not move:
                    alt = "after" if k == "literal" else "after_step"
                    if donor.answer(train, p, d.width) != tuple(
                        map(int, entry[alt].split())
                    ):
                        raise ValueError(("Late substitution", d.number, k))
            count += 1
    print("openings", count)
    print("replies", 7 * count)


if __name__ == "__main__":
    run()
