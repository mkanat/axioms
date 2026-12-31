"""Audit noncontiguous presences and absences with the separate positional index."""

from __future__ import annotations

import argparse
import subprocess
from collections import defaultdict
from pathlib import Path
from random import Random
from struct import Struct
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT
from ai.training.prose.overlap.audit import UNAVAILABLE
from ai.training.prose.overlap.depth.run import layout
from ai.training.prose.overlap.frames.run import QUERY, SITES
from ai.training.prose.overlap.pairs.audit import read
from ai.training.prose.overlap.run import compile_scan

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.prose.overlap.pairs.audit import Answer

QUESTION = Struct("<17I")
RESULT = Struct("<2I")
CAP = 2048
SAMPLE = 512


class Test(NamedTuple):
    """Only the pattern is visible to the separate search process."""

    panel: str
    pattern: Answer
    expected: int


def take(path: Path, width: int, indexes: list[int]) -> Iterator[Answer]:
    """Read selected rows only, without scanning large tables."""
    row = Struct(f"<{width}I")
    with path.open("rb") as stream:
        for i in indexes:
            stream.seek(row.size * i)
            yield row.unpack(stream.read(row.size))


def draw(path: Path, size: int, rng: Random) -> list[int]:
    """Take a fixed simple random sample of distinct rows from each source."""
    n, extra = divmod(path.stat().st_size, size)
    if extra:
        raise ValueError("Incomplete source record")
    return sorted(rng.sample(range(n), min(n, SAMPLE)))


def arrangement(
    source: Path, depth: Path | None, n: int, rng: Random
) -> Iterator[Test]:
    """Sample one set per size, independently of the saved observations."""
    name = "orders" if n == 6 else "cross"
    rows = draw(source / name, 4 * n, rng)
    words = take(source / name, n, rows)
    triples = take(source / (name + ".cells"), 1 if n == 6 else 2, rows)
    shapes = {k: layout(n, k) for k in range(3, 7 if depth else 4)}
    higher = take(depth / name, 22 if n == 6 else 74, rows) if depth else None
    for row, masks in zip(words, triples, strict=True):
        bits = sum(x << (32 * i) for i, x in enumerate(masks))
        pos = next(higher) if higher else ()
        offset = 0
        for size, tests in shapes.items():
            choice = rng.randrange(len(tests))
            places = tests[choice]
            pattern = tuple(
                row[i] if i in places else UNAVAILABLE
                for i in range(places[0], places[-1] + 1)
            )
            # One is impossible as a real match. It marks existence-only data.
            expected = (bits >> choice) & 1 if size == 3 else pos[offset + choice]
            tag = name if depth else "reply_" + name
            yield Test(f"{tag}_{size}", pattern, expected)
            if size > 3:
                offset += len(tests)


def frame(work: Path, rng: Random) -> Iterator[Test]:
    """Check a random observation depth and the reversed pair for each frame."""
    rows = draw(work / "queries", QUERY.size, rng)
    questions = take(work / "queries", QUERY.size // 4, rows)
    sites = take(work / "sites", SITES.size // 4, rows)
    for (d, side, k, a, b, *inside), witnesses in zip(questions, sites, strict=True):
        level = rng.randrange(k + 1)
        words = [a, *([UNAVAILABLE] * (d - 1)), b]
        for j in range(1, level + 1):
            words[d - j if side else j] = inside[j - 1]
        yield Test(f"frame_{d}", tuple(words), witnesses[level])
        yield Test(f"reverse_{d}", (b, *([UNAVAILABLE] * (d - 1)), a), witnesses[6])


def summary(questions: list[Test], output: Path) -> None:
    """Separate skipped expensive queries and report the matched negatives."""
    totals: dict[str, list[int]] = defaultdict(lambda: [0] * 6)
    for item, (_, first) in zip(questions, read(RESULT, output), strict=True):
        row = totals[item.panel]
        row[0] += 1
        if first == UNAVAILABLE:
            row[1] += 1
            continue
        if bool(first) != bool(item.expected) or (
            item.expected > 1 and item.expected != first
        ):
            raise ValueError(f"Positional check disagrees with {item.panel}")
        row[2] += bool(first)
        row[3] += not first
        if UNAVAILABLE in item.pattern:
            row[4] += bool(first)
            row[5] += not first
    print("panel sample skipped present absent gapped_present gapped_absent")
    for name, counts in sorted(totals.items()):
        print(name, *counts)
    print("total", *(sum(c) for c in zip(*totals.values(), strict=True)))


def run(root: Path, split: str, *, pilot: bool, joint: bool) -> None:
    """Answer the selected questions with a bounded number of index positions."""
    base = root / "prose" / "overlap"
    rng = Random(20261231)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - reproducible sampling
    questions = []
    for n in (6, 10):
        questions.extend(
            arrangement(base / "collections" / split, base / "depth" / split, n, rng)
        )
    questions.extend(frame(base / "frames" / split, rng))
    if joint:
        for n in (6, 10):
            questions.extend(
                arrangement(base / "replies" / "joint" / split, None, n, rng)
            )
    with TemporaryDirectory(dir=base) as temp:
        stage = Path(temp)
        with (stage / "queries").open("wb") as output:
            for q in questions:
                output.write(QUESTION.pack(*q.pattern, *([0] * (17 - len(q.pattern)))))
        subprocess.run(
            [
                compile_scan("spot", stage),
                root / "links" / "index",
                stage / "queries",
                str(UNAVAILABLE if pilot else CAP),
                stage / "results",
            ],
            check=True,
        )
        summary(questions, stage / "results")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--joint", action="store_true")
    args = parser.parse_args()
    if args.pilot and (args.split != "dev" or args.joint):
        parser.error("Pilot supports development without the separate ledger batch")
    run(
        ROOT / "prose" / "pilot" if args.pilot else ROOT,
        args.split,
        pilot=args.pilot,
        joint=args.joint,
    )
