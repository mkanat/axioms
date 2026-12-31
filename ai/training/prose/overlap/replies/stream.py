"""Answer the same piece queries in a single sequential training pass."""

from __future__ import annotations

import subprocess
from array import array
from collections import defaultdict
from pathlib import Path
from struct import Struct
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, override

from ai.training.prose.overlap.audit import STEP, STRIDE, UNAVAILABLE, numbers
from ai.training.prose.overlap.pairs.audit import complete, read
from ai.training.prose.overlap.pairs.prepare import SIX
from ai.training.prose.overlap.replies.exposure import replies
from ai.training.prose.overlap.replies.pieces import Evidence, Pieces
from ai.training.prose.overlap.run import compile_scan

if TYPE_CHECKING:
    from io import BufferedReader

    from ai.training.prose.overlap.audit import Records
    from ai.training.prose.overlap.pairs.audit import Answer
    from ai.training.prose.overlap.replies.exposure import Ledger


INTERVALS = tuple((a, b) for a in range(5) for b in range(a + 2, 7))
FIELDS = Struct("<15I")


def gather(work: Path, sources: list[Ledger], path: Path) -> None:
    """Retain the recorded order and every occurrence of a repeated question."""
    sites = iter(numbers(work / "positions"))
    with path.open("wb") as stream:
        for source in sources:
            earlier = iter(numbers(work / source.name / "earlier"))
            for _, words in replies(source.path):
                if complete(words) and not next(sites) and not next(earlier):
                    stream.write(SIX.pack(*words))
            if next(earlier, None) is not None:
                raise ValueError("Extra local records")
    if next(sites, None) is not None:
        raise ValueError("Extra training records")


def verify(train: Path, work: Path) -> None:
    """Reread every positive substring in training and check both subintervals."""
    size = train.stat().st_size // 4
    bins = [array("Q") for _ in range(0, size, STEP)]
    data = numbers(work / "questions")
    table = numbers(work / "hits")
    if len(table) * 6 != len(data) * 15:
        raise ValueError("Piece counts differ")
    parents = [
        (INTERVALS.index((a, b - 1)), INTERVALS.index((a + 1, b))) if b > a + 2 else ()
        for a, b in INTERVALS
    ]
    for row in range(0, len(table), 15):
        for bit, p in enumerate(table[row : row + 15]):
            if p:
                if any(not table[row + j] for j in parents[bit]):
                    raise ValueError("A piece contains an absent piece")
                bins[p // STEP].append((p << 32) | (row + bit))
    with train.open("rb") as stream:
        for i, group in enumerate(bins):
            if not group:
                continue
            lo = i * STEP
            stream.seek(4 * lo)
            text = memoryview(stream.read((STEP + 5) * 4)).cast("I")
            for item in group:
                p = (item >> 32) - lo
                row, bit = divmod(item & UNAVAILABLE, 15)
                a, b = INTERVALS[bit]
                if text[p : p + b - a] != data[row * 6 + a : row * 6 + b]:
                    raise ValueError("Wrong training occurrence")
    print("piece witnesses verified", sum(map(len, bins)), flush=True)


def width(words: Answer, hits: Answer, unknown: int) -> int:
    """Get the last size with no missing interval."""
    if max(words) >= unknown:
        return 0
    return min(
        (b - a - 1 for (a, b), p in zip(INTERVALS, hits, strict=True) if not p),
        default=6,
    )


class Sequential(Pieces):
    """Use streamed answers and recheck a fixed sample with the positional index."""

    def __init__(
        self, train: Path, text: BufferedReader, positions: BufferedReader, work: Path
    ) -> None:
        """Read the original ID rows alongside the first-witness rows."""
        super().__init__(train, text, positions)
        self.rows = zip(
            read(SIX, work / "questions"), read(FIELDS, work / "hits"), strict=True
        )
        self.n = self.checks = 0

    @override
    def largest(self, words: Answer) -> int:
        """Check alignment of the queries before using any results."""
        original, hits = next(self.rows)
        if original != words:
            raise ValueError("Reply order differs")
        result = width(words, hits, len(self.counts) - 1)
        if self.n % STRIDE == 0:
            if super().largest(words) != result:
                raise ValueError("Independent lookup differs")
            self.checks += 1
        self.n += 1
        return result


def report(data: Records, sources: list[Ledger], work: Path) -> None:
    """Use the unchanged supplied-source policy and width definitions."""
    with TemporaryDirectory(dir=work) as temp:
        stage = Path(temp)
        (stage / "replies").mkdir()
        gather(work, sources, stage / "questions")
        train = data.train / "text"
        subprocess.run(
            [
                compile_scan("replies/contiguous", stage),
                train,
                stage / "questions",
                stage / "hits",
            ],
            check=True,
        )
        verify(train, stage)
        print("writer source total", *range(7))
        with (
            train.open("rb") as text,
            (data.train / "positions").open("rb") as positions,
        ):
            index = Sequential(data.train, text, positions, stage)
            evidence = Evidence(data, work, index)
            for source in sources:
                totals: dict[str, list[int]] = defaultdict(lambda: [0] * 7)
                for key, k in evidence.lengths(source):
                    totals["all"][k] += 1
                    totals[key][k] += 1
                for key, counts in sorted(totals.items()):
                    print(source.name, key, sum(counts), *counts, flush=True)
            if (
                next(evidence.sites, None) is not None
                or next(index.rows, None) is not None
            ):
                raise ValueError("Unused evidence")
            print("independent widths", index.checks, "of", index.n)
        for name in ("questions", "hits"):
            (stage / name).replace(work / name)
