"""Check every cut against the source, then replay a sample with files truncated."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.corpus.pg19 import DEST
from ai.training.parallel.revision.errata.collect import MARKS, read
from ai.training.parallel.revision.errata.open.letters import Inventory
from ai.training.parallel.revision.errata.open.order import order
from ai.training.parallel.revision.errata.open.passage import finish
from ai.training.parallel.revision.errata.open.run import results
from ai.training.parallel.revision.errata.open.streams import Cut, cuts, ids
from ai.training.parallel.revision.errata.open.writer import Writer, advance

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.parallel.revision.errata.open.run import Result


def reference(lines: list[bytes]) -> Iterator[tuple[Cut, list[str]]]:
    """Match forward from X, independently of the main backward search."""
    active = -75
    for i, line in enumerate(lines):
        before = i - active < 75
        raw = line.lower()
        if b"errata" in raw or b"transcrib" in raw:
            active = i
        if not before and active != i:
            continue
        tokens = line.decode().split()
        for j, token in enumerate(tokens):
            if "errata" in token.lower() or "transcrib" in token.lower():
                before = True
            if not before or token not in MARKS or len(tokens) - j < 5:
                continue
            if tokens[j + 2] not in MARKS or not tokens[j + 1].isalpha():
                continue
            for k in range(j + 3, min(len(tokens), j + 10)):
                if tokens[k] not in MARKS:
                    continue
                if k > j + 3:
                    yield (
                        Cut(
                            i,
                            k + 1,
                            tokens[j + 1],
                            tuple(tokens[j + 3 : k]),
                            tokens[k],
                            tokens[j + 2],
                        ),
                        tokens[k + 1 :],
                    )
                break


def replay(q: Result, lines: list[bytes], writer: Writer, step: int) -> None:
    """Physically discard all evidence following the visible quote before replay."""
    current = b" ".join(lines[q.row].split()[: q.stop])
    source = [*lines[: q.row], current]
    events = list(cuts(source))
    if not events or (events[-1].row, events[-1].stop) != (q.row, q.stop):
        raise ValueError(f"Cut not found at {q.name}, {q.row}, {q.stop}")
    for c, book in advance(source, events, writer.lexicon):
        if c != events[-1]:
            continue
        forecast = writer.predict(c, book, step)
        actual = finish(book, c, forecast.answers["joint"])
        traits = (
            forecast.all_choices,
            forecast.in_book,
            forecast.local_nearest,
            forecast.scope,
            forecast.direction,
        )
        if (
            traits != (q.size, q.local, q.minimum, q.scope, q.direction)
            or forecast.answers != q.answers
            or {k: list(v) for k, v in actual.answers.items()} != q.endings
        ):
            raise ValueError(f"Changed prediction at {q.name}, {q.row}, {q.stop}")
    if q.fresh and any(q.target.encode() in line.split() for line in source):
        raise ValueError(f"Already present at {q.name}, {q.row}, {q.stop}")


def verify(split: str, writer: Writer, step: int) -> None:
    """Read every source book, with or without openings, in prepared order."""
    saved = results(split)
    i = j = 0
    for name in ids(split):
        rows = (DEST / "parts" / name).read_bytes().splitlines()
        for c, tail in reference(rows):
            q = next(saved)
            prefix = name, c.row, c.stop, c.word, " ".join(c.bridge)
            if (
                (q.name, q.row, q.stop, q.x, q.bridge) != prefix
                or q.suffix != tail[:128]
                or q.length != len(tail)
                or q.target != (tail[0] if tail else "")
                or q.words != [w for w in tail if w.isalpha()][:3]
            ):
                raise ValueError(f"Inconsistent source at {name}, {c.row}, {c.stop}")
            if split != "check" or i % 131 == 0 or (q.scope and i % 53 == 0):
                replay(q, rows, writer, step)
                j += 1
            i += 1
    if next(saved, None) is not None:
        raise ValueError(f"Unexpected extra cases in {split}")
    print(split, i, "source matches", j, "truncated predictions replayed exactly")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("splits", nargs="+", choices=("check", "dev", "test"))
    args = parser.parse_args()
    fixed = Writer(Inventory.load(), read("learn"))
    walk = order()
    for part in args.splits:
        verify(part, fixed, walk)
