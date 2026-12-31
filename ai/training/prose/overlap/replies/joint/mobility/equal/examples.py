"""Show a concrete alternative placement that can distinguish two replies."""

from __future__ import annotations

import argparse
import mmap
from bisect import bisect_right
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT
from ai.training.corpus.links.lookup import Paragraphs
from ai.training.prose.overlap.audit import numbers
from ai.training.prose.overlap.replies.joint.depth.run import EARLIER
from ai.training.prose.overlap.replies.joint.mobility.equal.direct import (
    comparisons,
)
from ai.training.prose.overlap.replies.joint.mobility.equal.report import (
    METRICS,
    SHAPES,
)
from ai.training.prose.overlap.replies.joint.mobility.report import PAIRS

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.prose.overlap.replies.joint.mobility.equal.direct import (
        Direct,
    )


class Trace(NamedTuple):
    """A comparison, its choice and the first additional occupied position."""

    pair: Direct
    shape: int
    preferred: str
    label: str


def trace(pair: Direct) -> Trace | None:
    """Find the first placement contributing to a strict X preference."""
    item = pair.item
    if (
        "same_lexical" not in pair.panels()
        or EARLIER[item.question.method] != "opening"
    ):
        return None
    choice = item.compare(item.shared)[METRICS.index("X_more")]
    if choice == 1:
        return None
    preferred = "issued" if choice == 0 else "rival"
    actual = pair.outcome()
    outcome = (
        "neither"
        if actual == "neither"
        else "correct"
        if preferred == actual
        else "error"
    )
    for i, s in enumerate(SHAPES):
        if s.role or s.new == s.old or not (item.shared & (1 << s.pair)):
            continue
        a, b = item.issued[i], item.rival[i]
        if bool(a.k) != bool(b.k) and bool(a.k) == (choice == 0):
            return Trace(pair, i, preferred, outcome)
    raise ValueError("Preference with no additional placement")


def selection(split: str) -> Iterator[Trace]:
    """Keep the first occurrence of each outcome, without discarding mistakes."""
    seen: set[str] = set()
    for pair in comparisons(ROOT / "prose", split):
        example = trace(pair)
        if example and example.label not in seen:
            seen.add(example.label)
            yield example


def witness(
    example: Trace,
    starts: memoryview[int],
    source: Paragraphs,
    words: dict[int, str],
) -> None:
    """Verify the first supporting training passage and print the alternative offsets."""
    item = example.pair.item
    s = SHAPES[example.shape]
    c = example.pair.evidence.choice
    x, y = PAIRS[s.pair]
    a, b = item.issued[example.shape], item.rival[example.shape]
    pos, selected = (
        (a.start, c.issued) if example.preferred == "issued" else (b.start, c.rival)
    )
    row = bisect_right(starts, pos) - 1
    offset = pos - starts[row]
    page = source.by_row(row)
    excerpt = source.text(row).casefold().split()[offset : offset + s.new + 1]
    if [excerpt[i] for i in (0, s.new - s.fixed, s.new)] != [
        words[c.left[x]],
        words[c.left[y]],
        words[selected],
    ]:
        raise ValueError("Incorrect witness")
    print("X", words[c.left[x]], -s.old, "to", -s.new, "Y", words[c.left[y]], -s.fixed)
    print(
        "sites n/count/first/last/start/stop",
        "/".join(map(str, a)),
        "/".join(map(str, b)),
    )
    print("support", pos, page.title, page.url, page.revision_url)
    print(*excerpt)


def examples(split: str) -> None:
    """Give a trace for each outcome that occurs in the sample."""
    items = list(selection(split))
    wanted: set[int] = set()
    for item in items:
        q = item.pair.evidence.choice
        wanted.update((*q.left, q.issued, q.rival))
    index = ROOT / "links" / "index"
    with (index / "words").open(encoding="utf-8") as f:
        words = {i: word.rstrip("\n") for i, word in enumerate(f) if i in wanted}
    first = [
        p - i - 2 for i, p in enumerate(numbers(ROOT / "prose" / split / "starts"))
    ]
    with (
        Paragraphs(split) as prompts,
        Paragraphs("train") as source,
        (index / "starts").open("rb") as stream,
        mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ) as data,
        memoryview(data).cast("I") as starts,
    ):
        for item in items:
            pair = item.pair
            q = pair.evidence.choice
            row = bisect_right(first, q.request) - 1
            page = prompts.by_row(row)
            end = q.request - first[row] + 1
            text = prompts.text(row).casefold().split()
            if text[end - 5 : end] != [words[x] for x in q.left]:
                raise ValueError("Unaligned visible words")
            answer = text[end]
            label = (
                "issued"
                if answer == words[q.issued]
                else "rival"
                if answer == words[q.rival]
                else "neither"
            )
            if pair.outcome() != label:
                raise ValueError("Changed author word")
            print(q.request, item.label, "direct", pair.evidence.issued.bit_count())
            print(page.title, page.url, page.revision_url)
            print(
                *text[end - 5 : end],
                "|",
                answer,
                "issued",
                words[q.issued],
                "rival",
                words[q.rival],
            )
            results = pair.item.compare(pair.item.shared)
            print(
                "X pair/more/first/last/ends",
                *[("issued", "tie", "rival")[i] for i in results[:5]],
            )
            witness(item, starts, source, words)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    args = parser.parse_args()
    examples(args.split)
