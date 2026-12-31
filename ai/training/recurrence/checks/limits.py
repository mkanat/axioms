"""Ask which true six-token endings *could* have won in the original ballots."""

from __future__ import annotations

import argparse
import csv
import struct
from array import array
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple, cast

from ai.training.completion.index import Index
from ai.training.recurrence.checks.pages import decide
from ai.training.recurrence.checks.rebuild import BASE, STUDY

if TYPE_CHECKING:
    from collections.abc import Iterator

type Words = tuple[int, ...]
type Record = dict[str, str]


def literal_support(index: Index, whole: Words) -> int:
    """Require the full suffix followed by the whole reference in a single row."""
    if max(whole) >= len(index.words):
        return 0
    offset, posts = min(
        ((i, index.witnesses(whole[i : i + 3], 3)) for i in range(len(whole) - 2)),
        key=lambda pair: len(pair[1]),
    )
    needed = array("I", whole)
    before = offset + 2
    after = len(whole) - before
    return sum(
        pos >= before and index.text[pos - before : pos + after] == needed
        for pos in posts
    )


class Match(NamedTuple):
    """The best vote count for the true answer and the number of its forms."""

    best: int
    forms: int


def moved_support(
    index: Index, sites: memoryview[int], prefix: Words, answer: Words, item: Record
) -> Match:
    """Count each way of spelling the answer separately by return offset."""
    width, b, c = map(int, (item["w"], item["b"], item["c"]))
    left = array("I", prefix[width : width + b])
    right = array("I", prefix[-c:])
    x = prefix[:width]
    counts = [0] * 7
    n = 0
    text = index.text
    rows = cast("Iterator[tuple[int,int,int,int]]", struct.iter_unpack("IIII", sites))
    for page, q, d, h in rows:
        if q < d + b + c:
            continue
        first = index.starts[page]
        pos = first + q
        if text[first + d : first + d + b] != left or text[pos - c : pos] != right:
            continue
        n += 1
        # A boundary contributes 0. The reference contains six real tokens,
        # so no partial training row crossing a boundary can ever count.
        emitted = tuple(text[pos : pos + h])
        if h < 6:
            end = pos + h + d
            emitted = (emitted + x + tuple(text[end : end + 6]))[:6]
        counts[h] += emitted == answer
    if n != int(item["sites"]):
        raise ValueError("Inconsistent number of aligned sites")
    return Match(max(counts), sum(v > 0 for v in counts))


def tally(
    totals: dict[str, Counter[str]], answer: Words, z: Record, a: int, match: Match
) -> None:
    """Bound the number correct at fixed permitted choices."""
    decision = decide(z, "ordinary")
    b = match.best
    top_a, _, _, top_b, *_ = map(int, z["ordinary_votes"].split())
    truth = " ".join(map(str, answer))
    first = truth == decision.suffix
    second = truth == decision.mixed
    if a > top_a or (first and a != top_a):
        raise ValueError("Inconsistent literal support")
    if b > top_b or (second and b != top_b):
        raise ValueError("Inconsistent movement support")
    for group in ("all", decision.tied):
        t = totals[group]
        t["n"] += 1
        t["suffix"] += first
        t["s_top"] += a == top_a
        t["s_any"] += a > 0
        t["move"] += second
        t["m_top"] += b == top_b
        t["m_any"] += b > 0
        t["both"] += a > 0 and b > 0
        t["neither"] += a == b == 0
        t["forms"] += match.forms > 1
        t["gain_unique"] += second and a == 0
        t["loss_unique"] += first and b == 0


def run(split: str) -> None:
    """Separate missing proposals from choices within the tied lead."""
    directory = STUDY.parent / "checks"
    index = Index(BASE / "index")
    with (STUDY / f"{split}.new").open(encoding="utf-8") as extra:
        for word in extra:
            index.ids[word.rstrip("\n")] = len(index.ids)
    with (STUDY / "frames").open(encoding="utf-8") as source:
        intervals = [tuple(map(int, s.split()[5:7])) for s in source]
    sites = memoryview((STUDY / "sites").read_bytes())
    totals: dict[str, Counter[str]] = defaultdict(Counter)
    with (
        (BASE / f"{split}.txt").open(encoding="utf-8") as text,
        (directory / f"{split}.tsv").open(encoding="utf-8") as variants,
        (STUDY / f"{split}.tsv").open(encoding="utf-8") as moves,
        (STUDY.parent / "suffix" / f"{split}.tsv").open(encoding="utf-8") as ends,
    ):
        current = -1
        line: Words = ()
        for z, m, s in zip(
            *(csv.DictReader(file, delimiter="\t") for file in (variants, moves, ends)),
            strict=True,
        ):
            if any((o["row"], o["cut"]) != (z["row"], z["cut"]) for o in (m, s)):
                raise ValueError("Different cuts")
            decision = decide(z, "ordinary")
            if decision.suffix == decision.mixed:
                continue
            r, q = int(z["row"]), int(z["cut"])
            while current < r:
                current += 1
                line = tuple(index.ids[word] for word in next(text).casefold().split())
            answer = line[q : q + 6]
            if len(answer) != 6:
                continue
            a = literal_support(index, line[q - int(s["width"]) : q + 6])
            start, n = intervals[int(m["frame"])]
            match = moved_support(
                index, sites[16 * start : 16 * (start + n)], line[:q], answer, m
            )
            tally(totals, answer, z, a, match)
    print("group", *totals["all"])
    for key, t in totals.items():
        print(key, *t.values())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    run(parser.parse_args().split)
