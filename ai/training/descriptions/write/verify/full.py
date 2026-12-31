"""Rebuild every reply from the retained alignment positions, without lookup tables."""

from __future__ import annotations

import argparse
import subprocess
from collections import Counter
from contextlib import ExitStack
from itertools import groupby
from operator import itemgetter
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.descriptions.write.verify.load import (
    BLANK,
    DATA,
    PREFIX,
    ROOT,
    Pairs,
    Request,
    numbers,
)
from ai.training.descriptions.write.verify.run import (
    Witnesses,
    check_reply,
    compile_binary,
)
from ai.training.descriptions.write.verify.votes import Answer, Present

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.descriptions.write.verify.positions import Words


def records(
    path: Path, stage: str, labels: list[str], outputs: Path | None
) -> Iterator[tuple[str, Request]]:
    """Read requests and optionally each corresponding decision in lockstep."""
    with ExitStack() as stack:
        requests = stack.enter_context(path.open(encoding="utf-8"))
        replies = {}
        if outputs:
            for label in labels:
                dest = outputs.with_suffix(f".{label}.{stage}.tsv")
                replies[label] = stack.enter_context(dest.open(encoding="utf-8"))
        for line in requests:
            p, k, visible, prefix = line.removesuffix("\n").casefold().split("\t")
            if int(k) != len(prefix.split()) or (stage == "blank") != (k == "0"):
                raise ValueError("Malformed request", p, k)
            q = Request(int(p), int(k), (prefix or visible).split())
            for label, stream in replies.items():
                i, j, state, text = next(stream).removesuffix("\n").split("\t")
                if i != p or j != k or text != " ".join(text.split()):
                    raise ValueError("Malformed reply", label, p, k)
                q.replies[label] = state, text.split()
            yield visible, q
        for stream in replies.values():
            if next(stream, None) is not None:
                raise ValueError("Trailing reply")


def pages(
    queries: Path, split: str, outputs: Path | None = None
) -> Iterator[list[Request]]:
    """Check that each group of prefixes belongs to the same visible paragraph."""
    dst = outputs / split if outputs else None
    blank = records(queries / f"{split}.blank.tsv", "blank", BLANK, dst)
    prefixes = records(queries / f"{split}.prefix.tsv", "prefix", PREFIX, dst)
    following = next(prefixes, None)
    for i, (visible, q) in enumerate(blank):
        if q.page != i:
            raise ValueError("Out of order opening", i)
        rows = [q]
        while following and following[1].page == i:
            current, request = following
            if current != visible or request.cut != len(rows):
                raise ValueError("Different text or wrong cut", i)
            if request.cut > 1 and request.tokens[:-1] != rows[-1].tokens:
                raise ValueError("A prefix changed", i)
            rows.append(request)
            following = next(prefixes, None)
        yield rows
    if following:
        raise ValueError("Extra prefix")


def prepare(
    base: Path, queries: Path, work: Path, split: str
) -> tuple[Path, dict[str, int]]:
    """Request direct physical lookups, sending only visible words."""
    index = base / "index"
    binary = compile_binary(work, "descriptions")
    ids = numbers(index, (q for rows in pages(queries, split, base) for q in rows))
    path = work / "direct.txt"
    with (
        (work / "queries.txt").open("w+", encoding="ascii") as source,
        path.open("w", encoding="ascii") as out,
    ):
        for rows in pages(queries, split):
            for q in rows:
                values = map(ids.__getitem__, q.tokens)
                source.write(f"{q.page} {q.cut} {' '.join(map(str, values))}\n")
        source.seek(0)
        subprocess.run([binary, index], stdin=source, stdout=out, check=True)
    return path, ids


def evidence(path: Path) -> Iterator[tuple[int, Words]]:
    """Read an ordered record of the retained source positions."""
    with path.open(encoding="ascii") as trace:
        for line in trace:
            p, _, values = line.partition("\t")
            yield int(p), tuple(map(int, values.split()))


def direct(path: Path, *, present: bool) -> Iterator[tuple[int, Words]]:
    """Read either the visible description or literal section of the direct scan."""
    with path.open(encoding="ascii") as stream:
        for line in stream:
            p, kind, *rest = line.split()
            if kind == "present":
                if present:
                    yield int(p), tuple(map(int, rest))
            elif present:
                return
            else:
                yield int(p), (int(kind), *map(int, rest))


def collect(groups: Iterator[tuple[int, Words]]) -> Iterator[tuple[int, list[Words]]]:
    """Buffer at most one group of recorded positions."""
    for key, rows in groupby(groups, key=itemgetter(0)):
        yield key, [words for _, words in rows]


class Reader:
    """Supply empty rows for absent records without silently dropping any others."""

    def __init__(self, data: Iterator[tuple[int, Words]]) -> None:
        """Open a grouped stream."""
        self.stream = collect(data)
        self.next = next(self.stream, None)

    def take(self, i: int) -> list[Words]:
        """Read positions for one prompt."""
        if not self.next or self.next[0] > i:
            return []
        if self.next[0] < i:
            raise ValueError("Out of order trace", i)
        answer = self.next[1]
        self.next = next(self.stream, None)
        return answer


def check_anchor(pairs: Pairs, source: Witnesses, row: Words, longest: int) -> None:
    """Check recorded alignment bounds and recompute every agreement."""
    page, i, j, width = row[:4]
    if (
        not 1 <= width <= 48
        or min(i, j, page) < 0
        or page >= len(pairs.frequency)
        or (width != longest and width < max(3, longest - 2))
    ):
        raise ValueError("Incorrect width or position")
    pos = pairs.prose.starts[page] + j
    if pos + width >= pairs.prose.starts[page + 1] or i + width > len(source.visible):
        raise ValueError("Anchor ran past End")
    if (
        width < 48
        and i + width < len(source.visible)
        and source.visible[i + width] == pairs.prose.text[pos + width]
    ):
        raise ValueError("Anchor stopped early")
    source.accept(pairs, i, width, [pos])


def replay(
    base: Path, queries: Path, split: str, details: Path, ids: dict[str, int]
) -> Counter[str]:
    """Recompute placements and decisions from the given source offsets."""
    pairs = Pairs(base / "index")
    report: Counter[str] = Counter()
    origins = Reader(evidence(base / f"{split}.evidence.tsv"))
    complete = Reader(direct(details, present=True))
    remainder = Reader(direct(details, present=False))

    def answer(p: int) -> Answer:
        return Answer("end", pairs.names.tail(p)) if p else Answer("pass", ())

    def verify_one(batch: list[Request]) -> None:
        i = batch[0].page
        source = Witnesses(tuple(map(ids.__getitem__, batch[0].tokens)))
        expected = origins.take(i)
        for row in expected:
            check_anchor(pairs, source, row, expected[0][3])
        for k, length, n, r in complete.take(i):
            source.inside.append(Present(source.visible[k : k + length], n, r))
        actions = source.derive(pairs, expected, report)
        for q, (cut, p, c) in zip(batch, remainder.take(i), strict=True):
            if cut != q.cut:
                raise ValueError("Mismatched literal")
            given = tuple(map(ids.__getitem__, q.tokens)) if cut else ()
            candidate = actions.answer(given, answer(p), answer(c))
            check_reply(q, candidate, ids, report)

    for batch in pages(queries, split, base):
        i = batch[0].page
        try:
            verify_one(batch)
        except ValueError as error:
            error.add_note(f"article ordinal {i}")
            raise
        if i % 10000 == 9999:
            print(i + 1, "paragraphs checked", flush=True)
    if origins.next or complete.next or remainder.next:
        raise ValueError("Trailing trace")
    del report["checked_positions"], report["sampled_intervals"]
    return report


def main() -> None:
    """Replay a sealed pilot, development or released test split."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("The pilot uses development rows only")
    base = ROOT / "pilot" if args.pilot else ROOT
    queries = DATA / "checks" / ("pilot" if args.pilot else "")
    folder = ROOT / "verify"
    folder.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=folder) as t:
        details, ids = prepare(base, queries, Path(t), args.split)
        counts = replay(base, queries, args.split, details, ids)
    for label, total in sorted(counts.items()):
        print(label, total)
    print("All retained positions, placements and replies agree.")


if __name__ == "__main__":
    main()
