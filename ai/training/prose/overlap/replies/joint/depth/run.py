"""Collect the last five origins with each issued proposal before reading outcomes."""

from __future__ import annotations

import argparse
import subprocess
from bisect import bisect_right
from collections import Counter
from heapq import merge, nsmallest
from itertools import groupby
from operator import itemgetter
from pathlib import Path
from random import Random
from struct import Struct
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT
from ai.training.prose.overlap.audit import UNAVAILABLE, numbers
from ai.training.prose.overlap.collections.run import CROSS
from ai.training.prose.overlap.pairs.audit import read
from ai.training.prose.overlap.pairs.prepare import SIX, Opening, sparse
from ai.training.prose.overlap.replies.exposure import CAP, replies
from ai.training.prose.overlap.replies.joint.run import META as PARENT
from ai.training.prose.overlap.replies.joint.run import Case as ParentCase
from ai.training.prose.overlap.run import compile_scan

if TYPE_CHECKING:
    from collections.abc import Iterator
    from typing import BinaryIO

    from ai.training.prose.overlap.pairs.audit import Answer

SOURCES = (
    "one",
    "literal",
    "confirmed",
    "article",
    "opening",
    "interval",
    "partners",
    "joint",
    "column_tie",
)
EARLIER = ("returns", "history", "opening", "support_whole", "support_column")
VERSUS = ("vs_strong", "vs_history")
WRITERS = EARLIER + VERSUS
PAIR = Struct("<3I")
META = Struct("<4I")
WITNESS = Struct("<31I")


class Choice(NamedTuple):
    """A pair of different proposed Masses and the last five visible origins."""

    writer: int
    request: int
    sparse: int
    source: int
    left: Answer
    issued: int
    rival: int

    def put(self, meta: BinaryIO, words: BinaryIO) -> None:
        """Record a comparison and exactly two word rows."""
        if self.issued == self.rival:
            raise ValueError("Identical alternatives")
        meta.write(META.pack(self.writer, self.request, self.sparse, self.source))
        words.writelines(SIX.pack(*self.left, x) for x in (self.issued, self.rival))


def earlier(path: Path) -> Iterator[Choice]:
    """Use only the questions that already qualified in the earlier first panel."""
    crosses = iter(read(CROSS, path / "cross"))
    for row in read(PARENT, path / "groups"):
        q = ParentCase(*row)
        a, b = next(crosses), next(crosses)
        if q.comparison:
            next(crosses)
        if q.first:
            if a[:5] != b[:5] or q.method >= len(EARLIER):
                raise ValueError("Unpaired earlier proposals")
            yield Choice(q.method, q.request, q.sparse, 0, a[:5], a[5], b[5])
    if next(crosses, None) is not None:
        raise ValueError("Extra proposals")


def delta(path: Path, i: int) -> Iterator[tuple[int, int, int]]:
    """Read an ordinary ledger of changes from the one-site column."""
    for rid, reply in replies(path):
        yield rid, i, reply[0]


def pairs(base: Path, split: str, stage: Path, *, pilot: bool) -> None:
    """Keep disagreements with distinct real proposals after five visible positions."""
    history = base.parent.parent / "history" / "pilot" if pilot else base / "history"
    strong = ".short_next" if pilot else ".strong_next"
    files = [
        base / "combined" / (split + ".next"),
        base / "literal" / (split + strong),
        history / (split + ".change"),
    ]

    first = [p - i - 2 for i, p in enumerate(numbers(base / split / "starts"))]
    differences = merge(*(delta(path, i) for i, path in enumerate(files)))
    no, short, end, real = ([0, 0] for _ in range(4))
    total = 0
    with (
        (base / "combined" / (split + ".prior")).open("rb", buffering=1 << 20) as prior,
        (stage / VERSUS[0]).open("wb") as strong_out,
        (stage / VERSUS[1]).open("wb") as article_out,
    ):
        for rid, group in groupby(differences, key=itemgetter(0)):
            total += 1
            row = bisect_right(first, rid) - 1
            if row >= len(first) - 1:
                raise ValueError("Unknown request")
            prior.seek(76 * rid + 24)
            default = int.from_bytes(prior.read(4), "little")
            choices = [default] * 3
            for _, i, proposal in group:
                choices[i] = proposal
            a = choices[0]
            for i, out in enumerate((strong_out, article_out)):
                b = choices[i + 1]
                if a == b:
                    no[i] += 1
                elif rid - first[row] < 4:
                    short[i] += 1
                elif not min(a, b) or max(a, b) == UNAVAILABLE:
                    end[i] += 1
                else:
                    real[i] += 1
                    out.write(PAIR.pack(rid, a, b))
        if prior.seek(0, 2) != 76 * first[-1]:
            raise ValueError("Incorrect prior length")
    print("comparison openings same fewer_than_five end_or_abstain eligible")
    for i, name in enumerate(VERSUS):
        print(
            name,
            first[-1],
            no[i] + first[-1] - total,
            short[i],
            end[i],
            real[i],
            flush=True,
        )


def combined(base: Path, split: str, stage: Path) -> Iterator[Choice]:
    """Sample each rival separately, keeping the winning source of the issued answer."""
    data = base / split
    starts, text, pages = (numbers(data / part) for part in ("starts", "text", "pages"))
    decided = (base / "combined" / (split + ".next.decisions")).read_bytes()
    first = [p - i - 2 for i, p in enumerate(starts)]
    if len(decided) != first[-1]:
        raise ValueError("Missing writer decisions")
    for i, name in enumerate(VERSUS):
        rng = Random(20261231)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - reproducible sampling
        selected = sorted(
            nsmallest(CAP, read(PAIR, stage / name), key=lambda _: rng.getrandbits(64))
        )
        cuts = []
        for rid, _, _ in selected:
            row = bisect_right(first, rid) - 1
            pos = rid + row + 2
            cuts.append(Opening(rid, row, pages[row], tuple(text[pos - 4 : pos + 1])))
        chosen = sparse(cuts)
        for j, (rid, a, b) in enumerate(selected):
            yield Choice(
                len(EARLIER) + i, rid, j in chosen, decided[rid], cuts[j].left, a, b
            )


def prepare(root: Path, split: str, stage: Path, *, pilot: bool) -> None:
    """Preserve the source order of the two independent comparisons."""
    base = root / "prose"
    pairs(base, split, stage, pilot=pilot)
    counts: Counter[int] = Counter()
    groups = [combined(base, split, stage)]
    if not pilot:
        groups.insert(0, earlier(base / "overlap" / "replies" / "joint" / split))
    with (stage / "meta").open("wb") as meta, (stage / "words").open("wb") as words:
        for group in groups:
            for case in group:
                counts[case.writer] += 1
                case.put(meta, words)
    print("writer sampled")
    for i, count in sorted(counts.items()):
        print(WRITERS[i], count, flush=True)


def run(root: Path, split: str, *, pilot: bool) -> None:
    """Request the same 31 shapes for both proposals, with one training pass."""
    target = root / "prose" / "overlap" / "replies" / "joint" / "depth" / split
    target.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=target.parent) as temp:
        stage = Path(temp)
        prepare(root, split, stage, pilot=pilot)
        (stage / "replies" / "joint" / "depth").mkdir(parents=True)
        subprocess.run(
            [
                compile_scan("replies/joint/depth/observe", stage),
                root / "links" / "index" / "text",
                stage / "words",
                stage / "witnesses",
            ],
            check=True,
        )
        for path in stage.iterdir():
            if path.is_file():
                path.replace(target / path.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("The pilot includes development only")
    run(ROOT / "prose" / "pilot" if args.pilot else ROOT, args.split, pilot=args.pilot)
