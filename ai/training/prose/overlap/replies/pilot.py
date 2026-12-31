"""Reproduce the small end-to-end ledger checks without using a real writer."""

from __future__ import annotations

import subprocess
from bisect import bisect_left, bisect_right
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.prose.overlap.audit import UNAVAILABLE, Records, numbers
from ai.training.prose.overlap.pairs.audit import complete, read
from ai.training.prose.overlap.pairs.prepare import SIX
from ai.training.prose.overlap.replies import pieces, stream
from ai.training.prose.overlap.replies.assembly import SETS
from ai.training.prose.overlap.replies.exposure import LEDGER, Ledger, replies
from ai.training.prose.overlap.replies.joint import (
    audit as joint_audit,
)
from ai.training.prose.overlap.replies.joint import (
    run as joint_run,
)
from ai.training.prose.overlap.replies.report import audit
from ai.training.prose.overlap.replies.run import run
from ai.training.prose.overlap.run import compile_scan

if TYPE_CHECKING:
    from ai.training.prose.overlap.pairs.audit import Answer

DEFAULTS = ("one_whole", "one_column", "three_column")


def proposals(data: Records, work: Path) -> list[Ledger]:
    """Include partial replies, abstentions, repeated Masses and exact answers."""
    starts = [p - i - 2 for i, p in enumerate(data.starts)]
    methods = []
    repeat = min(44000, (data.train / "counts").stat().st_size // 4 - 2)
    for i, default in enumerate(DEFAULTS):
        ledger = Ledger(f"method{i}", work / f"tiny{i}.changes", default)
        with ledger.path.open("wb") as output:
            for rid in range(i, len(data.six), 13 + i):
                words: Answer
                if rid % 5 == 0:
                    words = (UNAVAILABLE,) * 6
                elif rid % 5 == 1 or data.six[rid] == UNAVAILABLE:
                    words = (10, 0, 0, 0, 0, 0)
                elif rid % 5 == 2:
                    words = (repeat,) * 6
                else:
                    row = bisect_right(starts, rid) - 1
                    begin = rid + row + 3
                    words = tuple(data.text[begin : begin + 6])
                output.write(LEDGER.pack(rid, *words))
        methods.append(ledger)
    return methods


def pieces_in_training(data: Records, methods: list[Ledger]) -> dict[Answer, int]:
    """Enumerate every training interval up to six words for every query."""
    wanted = {
        words[a:b]
        for source in methods
        for _, words in replies(source.path)
        if complete(words)
        for a, b in SETS
    }
    found: dict[Answer, int] = {}
    text = numbers(data.train / "text")
    for i in range(2, len(text)):
        if not text[i]:
            continue
        for k in range(1, 7):
            piece = tuple(text[i : i + k])
            if 0 in piece:
                break
            if piece in wanted:
                found.setdefault(piece, i)
    print("distinct parts", len(wanted), "observed", len(found))
    return found


def compare(data: Records, methods: list[Ledger], work: Path) -> None:
    """Exhaustively verify exposure, piece widths and first occurrences."""
    known = pieces_in_training(data, methods)
    sites = iter(numbers(work / "positions"))
    hits = zip(
        read(SIX, work / "questions"), read(stream.FIELDS, work / "hits"), strict=True
    )
    answered = absent = 0
    pages = numbers(data.root / "prose" / data.split / "pages")
    first = [p - i - 2 for i, p in enumerate(data.starts)]
    for source in methods:
        local = iter(numbers(work / source.name / "earlier"))
        for rid, words in replies(source.path):
            if not complete(words):
                continue
            answered += 1
            trained = known.get(words, 0)
            if next(sites) != trained:
                raise ValueError("Wrong first training occurrence")
            if trained:
                continue
            row = bisect_right(first, rid) - 1
            begin = data.starts[bisect_left(pages, pages[row])]
            end = rid + row + 3
            seen = next(
                (
                    q
                    for q in range(begin, end - 5)
                    if tuple(data.text[q : q + 6]) == words
                ),
                0,
            )
            if next(local) != seen:
                raise ValueError("Wrong first local occurrence")
            if not seen:
                original, positions = next(hits)
                if original != words or positions != tuple(
                    known.get(words[a:b], 0) for a, b in stream.INTERVALS
                ):
                    raise ValueError("Wrong first training piece occurrence")
                absent += 1
        if next(local, None) is not None:
            raise ValueError("Unused local occurrence")
    if next(sites, None) is not None or next(hits, None) is not None:
        raise ValueError("Unused training evidence")
    print("complete replies", answered, "unsupplied", absent)


def check_joint(data: Records, ledgers: list[Ledger], work: Path) -> None:
    """Test the joint search on both fixtures with one-site fallbacks."""
    stage = work / "joint"
    (stage / "collections").mkdir(parents=True)
    letters = (data.root / "prose" / data.split / "letters").read_bytes()
    methods = [(source, work / source.name) for source in ledgers[:2]]
    joint_run.prepare(methods, letters, stage)
    train = data.train / "text"
    subprocess.run(
        [compile_scan("collections/observe", stage), train, stage], check=True
    )
    joint_audit.check(methods, letters, stage)
    joint_audit.audit(train, stage, pilot=True)


def pilot() -> None:
    """Compare both searches and audit the same cut assignments."""
    data = Records(ROOT / "prose" / "pilot", "dev")
    output = ROOT / "prose" / "overlap" / "replies"
    output.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output) as temp:
        work = Path(temp)
        methods = proposals(data, work)
        run(data, methods, work)
        audit(data.root, methods, work, pilot=True)
        sequential = StringIO()
        with redirect_stdout(sequential):
            stream.report(data, methods, work)
        individual = StringIO()
        with redirect_stdout(individual):
            pieces.report(data, methods, work)
        if individual.getvalue() not in sequential.getvalue():
            raise ValueError("Ledger width counts differ")
        compare(data, methods, work)
        check_joint(data, methods, work)


if __name__ == "__main__":
    pilot()
