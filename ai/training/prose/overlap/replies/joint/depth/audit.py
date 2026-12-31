"""Verify the two new position searches against earlier, smaller and direct ones."""

from __future__ import annotations

import argparse
import subprocess
from array import array
from bisect import bisect_right
from collections import defaultdict
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.prose.overlap.audit import STEP, UNAVAILABLE, numbers
from ai.training.prose.overlap.collections.report import ACROSS
from ai.training.prose.overlap.depth.audit import confirm
from ai.training.prose.overlap.pairs.audit import read
from ai.training.prose.overlap.pairs.prepare import SIX
from ai.training.prose.overlap.replies.exposure import CAP
from ai.training.prose.overlap.replies.joint.depth.report import (
    ALL,
    SHAPES,
    TIGHT,
    Author,
    observations,
)
from ai.training.prose.overlap.replies.joint.depth.run import (
    EARLIER,
    META,
    PAIR,
    VERSUS,
    WITNESS,
)
from ai.training.prose.overlap.replies.joint.report import assignments
from ai.training.prose.overlap.run import compile_scan
from ai.training.prose.overlap.spot import CAP as POSTINGS
from ai.training.prose.overlap.spot import QUESTION, Test, draw, summary, take

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.prose.overlap.replies.joint.depth.report import Evidence

SHARED = tuple(
    (i, ACROSS.triples.index(s)) for i, s in enumerate(SHAPES) if len(s) == 3
)


def original(parent: Path) -> Iterator[tuple[int, ...]]:
    """Read the first-position triple decisions in their previous layout."""
    for q, cross in assignments(parent):
        if q.first:
            yield (
                q.method,
                q.request,
                q.sparse,
                q.lexical,
                q.short,
                int(bool(q.own)),
                int(bool(q.other)),
                cross[0].crossing,
                cross[1].crossing,
            )


def previous(e: Evidence, expected: tuple[int, ...], author: Author) -> None:
    """Compare every smaller observation and panel flag with the earlier test."""
    q = e.choice
    actual = author.read(q)
    if expected[:7] != (
        q.writer,
        q.request,
        q.sparse,
        actual.lexical,
        actual.short,
        actual.word == q.issued,
        actual.word == q.rival,
    ):
        raise ValueError("Incorrect earlier comparison")
    if not e.paired():
        raise ValueError("An earlier signed reading is missing")
    for fresh, older in zip((e.issued, e.rival), expected[7:], strict=True):
        if any((fresh >> i) & 1 != (older >> j) & 1 for i, j in SHARED):
            raise ValueError("A triple decision disagrees")


def audit_labels(base: Path, split: str, work: Path, *, pilot: bool) -> None:
    """Check earlier signed readings and the contiguous decisions for exact proposals."""
    author = Author(base, split, work)
    earlier: Iterator[tuple[int, ...]] = (
        iter(()) if pilot else original(work.parent.parent / split)
    )
    references = shared = 0
    seen: set[tuple[int, int]] = set()
    pages = numbers(base / split / "pages")
    for e in observations(work):
        q = e.choice
        actual = author.read(q)
        row = bisect_right(author.first, q.request) - 1
        if q.sparse:
            item = q.writer, pages[row]
            if item in seen:
                raise ValueError("Repeated article in sparse comparison")
            seen.add(item)
        if q.writer < len(EARLIER):
            previous(e, next(earlier), author)
            shared += 1
        for candidate, bits in ((q.issued, e.issued), (q.rival, e.rival)):
            if candidate == actual.word:
                for k, tight in TIGHT.items():
                    if bool(bits & tight) != (actual.subsequent >= k):
                        raise ValueError("Contiguous decisions disagree")
                    references += 1
        if q.writer < len(EARLIER):
            for k in range(2, min(actual.width, 5) + 2):
                if not e.rival & TIGHT[k]:
                    raise ValueError("Missing literal alignment")
    if next(earlier, None) is not None:
        raise ValueError("Unused earlier trial")
    print("earlier questions", shared, "pairs", 10 * shared, "triples", 20 * shared)
    print("contiguous comparisons", references, "sparse", len(seen), flush=True)


def sample_check(base: Path, split: str, work: Path) -> None:
    """Verify the selected openings directly by the largest retained random key."""
    decided = (base / "combined" / (split + ".next.decisions")).read_bytes()
    selected: dict[int, dict[int, tuple[int, int]]] = defaultdict(dict)
    words = iter(read(SIX, work / "words"))
    for writer, rid, _, source in read(META, work / "meta"):
        a, b = next(words), next(words)
        if writer < len(EARLIER):
            continue
        group = selected[writer]
        if rid in group or source != decided[rid]:
            raise ValueError("Repeated comparison or inconsistent source")
        group[rid] = a[5], b[5]
    for i, name in enumerate(VERSUS):
        rng = Random(20261231)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - repeat sample
        group = selected[len(EARLIER) + i]
        drawn = len(group)
        largest = (-1, -1)
        smallest = (1 << 64, 0)
        size = 0
        for rid, a, b in read(PAIR, work / name):
            key = rng.getrandbits(64), rid
            size += 1
            if rid in group:
                if group.pop(rid) != (a, b):
                    raise ValueError("Disagreement changed")
                largest = max(largest, key)
            else:
                smallest = min(smallest, key)
        if group or largest >= smallest or drawn != min(size, CAP):
            raise ValueError("Sample mismatch")
        print(name, "draw verified from", size, flush=True)


def witnesses(training: Path, work: Path) -> None:
    """Verify all positive witnesses and require each smaller subset."""
    size = training.stat().st_size // 4
    bins = [array("Q") for _ in range(0, size, STEP)]
    smaller = [
        tuple(
            i for i, s in enumerate(SHAPES) if len(s) == len(t) - 1 and set(s) < set(t)
        )
        for t in SHAPES
    ]
    count = 0
    for places in read(WITNESS, work / "witnesses"):
        for i, p in enumerate(places):
            if p:
                if any(not places[j] for j in smaller[i]):
                    raise ValueError("A matching request has a missing subset")
                bins[p // STEP].append((p << 32) | (count + i))
        count += len(places)
    if count * SIX.size != (work / "words").stat().st_size * len(SHAPES):
        raise ValueError("Incorrect evidence size")
    confirm(training, work / "words", list(SHAPES), bins, 6)
    print("verified", sum(map(len, bins)), "of", count, flush=True)


def spot(root: Path, work: Path, *, pilot: bool) -> None:
    """Read exact first positions from an independent inverted index on a sample."""
    rng = Random(20261231)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - reproducible draw
    indexes = draw(work / "words", SIX.size, rng)
    words = take(work / "words", 6, indexes)
    hits = take(work / "witnesses", 31, indexes)
    questions = []
    for row, sites in zip(words, hits, strict=True):
        for k in range(2, 7):
            j = rng.choice([i for i in range(31) if (1 << i) & ALL[k]])
            shape = SHAPES[j]
            pattern = tuple(
                row[t] if t in shape else UNAVAILABLE for t in range(shape[0], 6)
            )
            questions.append(Test(str(k), pattern, sites[j]))
    with TemporaryDirectory(dir=work.parent) as temp:
        stage = Path(temp)
        with (stage / "queries").open("wb") as out:
            for q in questions:
                out.write(QUESTION.pack(*q.pattern, *([0] * (17 - len(q.pattern)))))
        subprocess.run(
            [
                compile_scan("spot", stage),
                root / "links" / "index",
                stage / "queries",
                str(UNAVAILABLE if pilot else POSTINGS),
                stage / "results",
            ],
            check=True,
        )
        summary(questions, stage / "results")


def replay(root: Path, split: str, work: Path, *, pilot: bool) -> None:
    """Reconstruct every disagreement by visiting every opening."""
    with TemporaryDirectory(dir=work.parent) as temp:
        stage = Path(temp)
        (stage / "replies" / "joint" / "depth").mkdir(parents=True)
        subprocess.run(
            [
                compile_scan("replies/joint/depth/candidates", stage),
                root,
                split,
                work,
                "pilot" if pilot else "full",
            ],
            check=True,
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("The pilot includes development only")
    root = ROOT / "prose" / "pilot" if args.pilot else ROOT
    source = root / "prose"
    folder = source / "overlap" / "replies" / "joint" / "depth" / args.split
    audit_labels(source, args.split, folder, pilot=args.pilot)
    replay(root, args.split, folder, pilot=args.pilot)
    sample_check(source, args.split, folder)
    witnesses(root / "links" / "index" / "text", folder)
    spot(root, folder, pilot=args.pilot)
