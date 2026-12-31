"""Issue every open request to competing writers without access to its continuation."""

from __future__ import annotations

import argparse
import struct
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.overlap import coverage
from ai.training.interval_end.after.evidence import Memory
from ai.training.interval_end.after.panel import ordered
from ai.training.interval_end.collect import WORK, books
from ai.training.interval_end.observations import Columns
from ai.training.interval_end.open.write import LIMIT, RULES, RUNS, Writer, word
from ai.training.interval_end.overlap import Scan, screened
from ai.training.interval_end.population import document
from ai.training.interval_end.traces import encode

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.interval_end.open.write import Decision, Option
    from ai.training.interval_end.population import Document


DEST = WORK / "open"
PANELS = ("fifth", "sixth")
RIVALS = ("joint", "guard", "combined", "exposure")
HEADER = struct.Struct("=iiiiBBB")
RECORD = struct.Struct("=" + "i" * (len(RULES) + 2 + len(RIVALS) * 7))
SAMPLE = 32


def group(panel: str) -> list[str]:
    """Advance beyond all four previously measured panels."""
    if panel == "dev":
        return screened(panel)
    start = 1024 + 256 * PANELS.index(panel)
    return ordered()[start : start + 256]


def audit() -> None:
    """Keep the chronological overlap screen of the prior experiments."""
    scan = Scan()
    for split, name, *_ in books():
        if split in {"dev", "test"}:
            scan.add(scan.read(name))
    for name in ordered()[:1024]:
        scan.add(scan.read(name))
    for panel in PANELS:
        folder = DEST / panel
        folder.mkdir(parents=True, exist_ok=True)
        with (folder / "screen.tsv").open("w", encoding="utf-8") as out:
            for book in group(panel):
                words = scan.read(book)
                spans = scan.find([scan.ids.get(t, -1) for t in words])
                print(
                    book,
                    coverage(spans, 0),
                    max((s[2] for s in spans), default=0),
                    sep="\t",
                    file=out,
                )
                scan.add(words)
        print(panel, len(keep(panel)), "retained", flush=True)


def keep(panel: str) -> list[str]:
    """Exclude a book at 1,000 covered words or a 256-word match."""
    if panel == "dev":
        return group(panel)
    lines = (DEST / panel / "screen.tsv").read_text(encoding="utf-8").splitlines()
    if [line.split()[0] for line in lines] != group(panel):
        raise ValueError("Incomplete overlap screen")
    return [
        b
        for b, c, n in (line.split() for line in lines)
        if int(c) < 1000 and int(n) < 256
    ]


def requests(src: Document) -> Iterator[tuple[int, int, list[int]]]:
    """Include every prefix of at least four tokens up to the end of the paragraph."""
    for row, line in enumerate(src.rows):
        for p in range(4, len(line) + 1):
            yield row, p, line[max(0, p - LIMIT) : p]


class Evidence(NamedTuple):
    """Preserve the chosen origin, distance, support and evidence for exact continuation."""

    z: int
    age: int
    width: int
    d: int
    exact: int
    hits: int
    total: int


def record(pick: Option) -> Evidence:
    """Use age -1 for a pending proposal, -2 for no proposal."""
    if pick:
        return Evidence(
            pick.z,
            pick.age,
            pick.width,
            pick.d,
            pick.exact,
            pick.cell.hits,
            pick.cell.size,
        )
    return Evidence(0, -2, 0, 0, 0, 0, 0)


def active(w: Writer, given: list[int], d: Decision) -> tuple[bytes, bool]:
    """Preserve every stronger proposal and try longer exact suffixes on all combined changes."""
    choices = d.choices()
    answers = [word(d, choices[k]) for k in RULES]
    change = any(word(d, choices[k]) != d.direct.word for k in RIVALS)
    exact = w.longer(given, d) if change else (d.width, d.direct.word)
    detail = [t for k in RIVALS for t in record(choices[k])]
    return RECORD.pack(*answers, *exact, *detail), change


def alternatives(d: Decision) -> tuple[int, ...]:
    """Reuse every identical partial answer across all rules."""
    if not d.active():
        return (d.direct.word,) * len(RUNS)
    choices = d.choices()
    return tuple(word(d, choices[k]) for k in RUNS)


def extend(w: Writer, prompt: list[int], first: Decision) -> list[list[int]]:
    """Reassess all intervals after every emission from each rule's own prompt."""
    out: list[list[int]] = []
    cache: dict[tuple[int, ...], tuple[int, ...]] = {(): alternatives(first)}
    for i in range(len(RUNS)):
        issued: list[int] = []
        for _ in range(6):
            tail = tuple(issued)
            if tail not in cache:
                cache[tail] = alternatives(w.step((prompt + issued)[-LIMIT:]))
            t = cache[tail][i]
            issued.append(t)
            if t <= 0:
                break
        out.append(issued)
    return out


def save(w: Writer, book: str, folder: Path) -> int:
    """Store one first answer for every position and sparse evidence for alternatives."""
    n = 0
    sequence = document(w.c.table, book)
    with (
        (folder / (book + ".bin")).open("wb") as f,
        (folder / (book + ".runs")).open("w", encoding="utf-8") as detail,
    ):
        for row, p, given in requests(sequence):
            d = w.step(given)
            block, changed = active(w, given, d) if d.active() else (b"", False)
            full = changed or n % SAMPLE == 0
            f.write(
                HEADER.pack(
                    row,
                    p,
                    given[-1],
                    d.direct.word,
                    d.width,
                    int(bool(block)),
                    int(full),
                )
            )
            if block:
                f.write(block)
            if full:
                print(
                    row,
                    p,
                    *(encode(r) for r in extend(w, given, d)),
                    sep="\t",
                    file=detail,
                )
            n += 1
    return n


def run(panel: str) -> None:
    """Use a single B index and periodically discard computed tail counts."""
    w = Writer(Memory(Columns()))
    folder = DEST / panel
    folder.mkdir(exist_ok=True, parents=True)
    total = 0
    with (folder / "requests.tsv").open("w", encoding="utf-8") as f:
        for i, book in enumerate(group(panel)):
            n = save(w, book, folder)
            total += n
            print(i + 1, book, total, len(w.mem.memo), flush=True)
            print(book, n, sep="\t", file=f)
            if len(w.mem.memo) > 180000:
                w.mem.memo = {k: v for k, v in w.mem.memo.items() if len(k[1]) < 2}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("panel", choices=("screen", "dev", *PANELS))
    args = cli.parse_args()
    if args.panel == "screen":
        audit()
    else:
        run(args.panel)
