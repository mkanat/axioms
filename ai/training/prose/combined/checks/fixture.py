"""Write a tiny, fully enumerated set of ballots with known overrides."""

from __future__ import annotations

from array import array
from itertools import accumulate
from struct import Struct
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable
    from pathlib import Path

    from ai.training.prose.combined.checks.report import Seq

NA = 2**32 - 1
TRAINING = (
    (8, 10, 1, 2, 3, 8, 4, 5, 6, 7, 11, 12, 13, 14, 15, 16, 17),
    (9, 1, 2, 3, 9, 4, 5, 6, 7, 11, 12, 13),
    (8, 9, 1, 2, 3, 8, 9, 4, 5, 6, 7),
    (8, 9, 18, 1, 2, 3, 8, 9, 18, 4, 5, 6, 7),
    (8, 19, 1, 2, 3, 4, 5, 6, 7, 11, 8, 12, 13, 14, 15, 16, 17),
    (3,),
)
A = (20, 21, 4, 5, 6, 7)
B = (21, 4, 5, 6, 7, 11)
C = (4, 5, 6, 7, 11, 20)
OTHER = (9, 4, 5, 6, 7, 11)
END = (0,) * 6
START = (20, 21, 10, 1, 2, 3)
TARGETS = (
    (*START, *A, 11, 12, 13, 14, 15, 16),
    (*START, *A, 11),
    (*START, *B),
    (20, 21, 19, 1, 2, 3, *C, 21, 12, 13),
    (*START, *OTHER),
    (*START, *OTHER),
    (*START, *OTHER),
    (3, 20, 21, 10, 1, 2, 3, 20, 21, 10, 1, 2, 3),
    (1, 2, 3),
    (4, 5, 6, 7, 11, 12),
)
PAGES = (0, 1, 2, 3, 3, 4, 4, 5, 6, 6)
CUTS = tuple(5 + i for i in accumulate(map(len, TARGETS[:7]), initial=0))
DECISION = Struct("<6I4B21I")
OPEN = Struct("<5I4B24I")
SITE = Struct("<2I4B")


def save(file: Path, values: Iterable[int]) -> None:
    """Keep record boundaries explicit in tests."""
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_bytes(array("I", values).tobytes())


def stream(path: Path, paragraphs: tuple[Seq, ...]) -> tuple[Seq, Seq]:
    """Preserve two initial sentinels and each separate End."""
    text = tuple([0, 0] + [w for row in paragraphs for w in (*row, 0)])
    starts = tuple(accumulate((len(r) + 1 for r in paragraphs), initial=2))
    save(path / "text", text)
    save(path / "starts", starts)
    return text, starts


def train(path: Path) -> tuple[Seq, Seq]:
    """Sort positions by the two predecessors, including Start."""
    text, starts = stream(path, TRAINING)
    locations = sorted(
        (w, text[i - 1], text[i - 2] if text[i - 1] else 0, i)
        for i, w in enumerate(text)
        if w
    )
    save(path / "positions", (t[3] for t in locations))
    save(
        path / "counts",
        accumulate([0, *(text.count(i) for i in range(1, 20))], initial=0),
    )
    return text, starts


def align(data: Seq, prefix: Seq) -> tuple[int, int]:
    """Compare every contiguous ending, favoring the first matching site."""
    for width in range(len(prefix), 0, -1):
        for end in range(width, len(data) + 1):
            if data[end - width : end] == prefix[-width:]:
                return width, end - 1
    return 0, 0


def prepare(path: Path) -> None:
    """Install the public interface for all tables using only integer Masses."""
    corpus, starts = train(path / "links" / "index")
    root = path / "prose"
    stream(root / "dev", TARGETS)
    save(root / "train" / "pages", range(len(TRAINING)))
    save(root / "dev" / "pages", PAGES)
    (root / "dev" / "letters").write_bytes(bytes([0, *([1] * 21)]))
    records = []
    runs = []
    spans = []
    for row in TARGETS:
        complete, site = align(corpus, row)
        runs.extend((site - len(row) + 1 if complete == len(row) else 0, 0))
        for p in range(1, len(row) + 1):
            w, last = align(corpus, row[:p])
            records.extend((w, int(bool(w)), int(bool(w)), last, 1, last, 1, 0))
            if p + 6 > len(row):
                spans.append(NA)
            else:
                length, end = align(corpus, row[p : p + 6])
                spans.append(end - 5 if length == 6 else 0)
    save(root / "literal" / "dev.one", records)
    save(root / "overlap" / "dev.rows", runs)
    save(root / "overlap" / "dev.six", spans)
    ledgers(root)
    save_moves(root, corpus, starts)


def ledgers(root: Path) -> None:
    """Use a different agreement, history or stopping condition at each cut."""
    a, b, c, d, e, f, g, _ = CUTS
    echo = CUTS[7] + 7
    raw = [(a, A), (d, C), (f, A)]
    first = [(b, A), (e, A)]
    slot = [(c, B)]
    ally = [(d, OTHER)]
    joint = [(a, OTHER), (e, OTHER), (g, OTHER)]
    history = [(echo, START)]
    for name, items in (
        ("returns/support/dev.column.replies", raw),
        ("returns/support/dev.whole.replies", raw),
        ("opening/dev.primary", first),
        ("opening/dev.column", first),
        ("history/dev.J-rest", slot),
        ("history/dev.J-both", ()),
        ("partners/dev.agreement", ally),
        ("history/dev.change", history),
        ("history/dev.sixchange", history),
        ("joint/dev.next", joint),
        ("joint/dev.six", joint),
        ("literal/dev.strong_next", [(f, END)]),
        ("literal/dev.strong_six", [(f, END)]),
        (
            "combined/dev.next",
            [(a, A), (b, A), (c, B), (d, OTHER), (e, OTHER), (f, END), (g, OTHER)],
        ),
        (
            "combined/dev.six",
            [(a, A), (b, A), (c, B), (d, C), (e, OTHER), (f, END), (g, OTHER)],
        ),
    ):
        save(root / name, (x for i, words in items for x in (i, *words)))


def save_moves(root: Path, corpus: Seq, starts: Seq) -> None:
    """Include two complete transfers and one cut through the new name."""
    data = bytearray()
    for n, r, h, result in ((CUTS[0], 0, 0, A), (CUTS[3], 4, 5, C)):
        origin = starts[r] + 4
        literal = corpus[origin + 1 : origin + 7]
        data.extend(
            DECISION.pack(
                n,
                origin,
                0,
                starts[r],
                0,
                1,
                2,
                1,
                h,
                3,
                1,
                1,
                1,
                *result,
                *literal,
                *literal,
            )
        )
    (root / "returns" / "dev.one.all").write_bytes(data)
    (root / "opening" / "dev.votes").write_bytes(
        OPEN.pack(CUTS[1], 1, 6, 0, 1, 2, 2, 3, 0, *([0] * 24))
    )
    (root / "opening" / "sites").write_bytes(SITE.pack(0, 5, 1, 0, 1, 0))
