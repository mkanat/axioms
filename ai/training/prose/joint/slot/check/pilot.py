"""Rebuild the small rehearsal from text and compare every filed proposal."""

from __future__ import annotations

import argparse
from itertools import zip_longest
from pathlib import Path
from struct import Struct
from typing import TYPE_CHECKING

from ai.training.prose.joint.slot.check.replay import (
    RULES,
    Book,
    decide,
    opening,
)

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.prose.joint.slot.check.replay import Result, Sequence

SOURCES = Path("tmp/symbols/prose/pilot/links")
JOINT = Path("tmp/symbols/prose/joint")
WORK = JOINT / "slot" / "check"
WRITER = WORK.parent / "pilot"
DONOR = Struct("<I76xI4xI36x")
ROW = Struct("<55I")
ANSWER = Struct("<7I")


def read(split: str, words: dict[str, int]) -> Iterator[tuple[int, Sequence]]:
    """Read source spellings and page identities without the numerical index."""
    with (
        (SOURCES / f"{split}.txt").open(encoding="utf-8") as f,
        (SOURCES / f"{split}.ids").open(encoding="ascii") as ids,
    ):
        for line, article in zip(f, ids, strict=True):
            yield (
                int(article),
                tuple(
                    words.setdefault(word, len(words))
                    for word in line.casefold().split()
                ),
            )


def replay(book: Book, words: dict[str, int]) -> Iterator[Result]:
    """Use only the visible text and the previously chosen column donor."""
    source = JOINT / "gap" / "pilot" / "forecasts"
    donors = {
        i: (length, donor)
        for i, length, donor in DONOR.iter_unpack(source.read_bytes())
        if donor
    }
    i = 0
    for _, paragraph in read("dev", words):
        for end in range(1, len(paragraph) + 1):
            if i in donors:
                length, donor = donors.pop(i)
                q = opening(book, paragraph[:end], i, length, donor)
                if q is not None:
                    yield decide(book, q)
            i += 1
    if donors:
        raise ValueError("Unmatched donors in the rehearsal")


def continuation(book: Book, at: int) -> Sequence:
    """Take six positions, keeping End and padding the remaining positions."""
    window = book.text[at : at + 6]
    if 0 in window:
        end = window.index(0)
        return (*window[:end], *(0 for _ in range(6 - end)))
    return window


def issue() -> None:
    """Record the independent decisions before looking up any outcomes."""
    WORK.mkdir(parents=True, exist_ok=True)
    words = {"": 0}
    book = Book(read("train", words))
    with (
        (WORK / "observations").open("wb") as rows,
        (WORK / "exact").open("wb") as exact,
        (WORK / "other").open("wb") as other,
    ):
        for result in replay(book, words):
            rows.write(ROW.pack(*result.flat()))
            for name, sink in (("exact", exact), ("other", other)):
                top = result.votes[name]
                if top.origin:
                    tail = continuation(book, result.query.donor + 1)[1:]
                    sink.write(ANSWER.pack(result.query.number, top.mass, *tail))


def compare(name: str) -> None:
    """Flag omissions and the first mismatched field, even for silent ballots."""
    ours = (WORK / name).read_bytes()
    theirs = (WRITER / name).read_bytes()
    structure = ROW if name == "observations" else ANSWER
    for i, (left, right) in enumerate(
        zip_longest(structure.iter_unpack(ours), structure.iter_unpack(theirs))
    ):
        if left == right:
            continue
        if left is None or right is None or left[0] != right[0]:
            raise ValueError(f"{name}, record {i}, request order changed")
        cols = [j for j, (a, b) in enumerate(zip(left, right, strict=True)) if a != b]
        if structure == ROW and 7 <= cols[0] < 51:
            print("Ballot", RULES[(cols[0] - 7) // 4])
        raise ValueError(f"{name}, request {left[0]}, fields {cols}\n{left}\n{right}")
    print(f"{name} matched {len(ours) // structure.size} records")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-only", action="store_true")
    if not parser.parse_args().verify_only:
        issue()
    for field in ("observations", "exact", "other"):
        compare(field)
