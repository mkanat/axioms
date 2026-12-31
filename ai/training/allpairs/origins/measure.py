"""Prepare forward queries and summarize the paired predictions of search.cpp."""

from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterator

ROOT = Path("tmp/symbols/brown")
FIRST = ("literal", "last", "suffix", "local", "all", "largest", "reverse")
SECOND = ("fresh_suffix", "fresh_all", "carry_suffix", "carry_all")


def rows(split: str) -> Iterator[tuple[str, list[str]]]:
    """Read the corpus interface in document order."""
    with (
        (ROOT / f"{split}.ids").open() as docs,
        (ROOT / f"{split}.txt").open() as texts,
    ):
        for doc, text in zip(docs, texts, strict=True):
            yield doc.strip(), text.casefold().split()


def questions(split: str) -> Iterator[tuple[str, list[str]]]:
    """Predict every eighth boundary with two following tokens."""
    for doc, row in rows(split):
        for i in range(8, len(row) - 1, 8):
            yield doc, row[i - 8 : i + 2]


def prepare(split: str) -> None:
    """Stream the training index input and all queries."""
    for doc, row in rows("train"):
        print(doc, *row)
    print()
    for _, question in questions(split):
        print(*question)


COUNTS = (
    "observed",
    "supported",
    "reachable_last",
    "reachable_local",
    "reachable_all",
    "reachable_reverse",
    "reachable_second_last",
    "reachable_second_all",
)


def comparisons(
    method: str, masks: dict[str, int], *, hit: bool, carried: bool
) -> Iterator[tuple[str, str]]:
    """Yield the relevant strata and their paired references."""
    gapped = masks["all"] != masks["suffix"]
    if method in FIRST:
        yield "first", "suffix"
        yield ("with_suffix" if masks["suffix"] else "no_suffix"), "suffix"
        if masks["literal"] != 510:
            yield "unseen", "suffix"
        if method == "all":
            yield "vs_local", "local"
            yield "vs_reverse", "reverse"
            if masks["suffix"]:
                yield "vs_local_with_suffix", "local"
        return
    yield "second", "fresh_suffix"
    if hit:
        yield "after_hit", "fresh_suffix"
    if gapped:
        yield "after_gap", "fresh_suffix"
        if hit:
            yield "after_gap_hit", "fresh_suffix"
        if carried:
            yield "carried_gap", "fresh_suffix"
            if hit:
                yield "carried_gap_hit", "fresh_suffix"


def summarize(split: str) -> None:
    """Pair answers on the same queries including fallbacks."""
    totals: dict[tuple[str, str], Counter[str]] = {}
    docs: dict[tuple[str, str], Counter[str]] = {}
    diagnostics: Counter[str] = Counter()
    for (doc, row), line in zip(questions(split), sys.stdin, strict=True):
        fields = line.split()
        diagnostics.update(dict(zip(COUNTS, map(int, fields[:8]), strict=True)))
        masks = dict(zip((*FIRST, *SECOND), map(int, fields[8:-1:2]), strict=True))
        answers = dict(zip((*FIRST, *SECOND), fields[9:-1:2], strict=True))
        carried = bool(int(fields[-1]))
        if carried and masks["carry_all"] != masks["fresh_all"]:
            raise ValueError("supported carry differs from rediscovery")
        if masks["carry_suffix"] != masks["fresh_suffix"]:
            raise ValueError("supported consecutive carry differs from fresh suffix")
        gapped = masks["all"] != masks["suffix"]
        hit = answers["all"] == row[8]
        diagnostics.update(
            {
                "carried": int(carried),
                "carried_after_hit": int(carried and hit),
                "gapped": int(gapped),
                "gapped_carry": int(carried and gapped),
                "gapped_carry_after_hit": int(carried and gapped and hit),
                "full_prefix_seen": int(masks["literal"] == 510),
            }
        )
        for method, answer in answers.items():
            target = row[8] if method in FIRST else row[9]
            for group, reference in comparisons(
                method, masks, hit=hit, carried=carried
            ):
                baseline = answers[reference]
                key = group, method
                stat = totals.setdefault(key, Counter())
                change = int(answer == target) - int(baseline == target)
                stat.update(
                    {
                        "n": 1,
                        "hit": int(answer == target),
                        "alpha": int(target.isalpha()),
                        "alpha_hit": int(target.isalpha() and answer == target),
                        "fallback": int(not masks[method]),
                        "changed": int(answer != baseline),
                        "win": int(change > 0),
                        "loss": int(change < 0),
                    }
                )
                docs.setdefault(key, Counter())[doc] += change
    print(
        "group",
        "method",
        "n",
        "hit",
        "alpha",
        "alpha_hit",
        "fallback",
        "changed",
        "win",
        "loss",
        "better",
        "same",
        "worse",
        sep="\t",
    )
    for (group, method), stat in sorted(totals.items()):
        diffs = docs[(group, method)].values()
        print(
            group,
            method,
            *stat.values(),
            sum(x > 0 for x in diffs),
            sum(x == 0 for x in diffs),
            sum(x < 0 for x in diffs),
            sep="\t",
        )
    for name, value in diagnostics.items():
        print(name, value, sep="\t", file=sys.stderr)


if __name__ == "__main__":
    {"prepare": prepare, "summarize": summarize}[sys.argv[1]](sys.argv[2])
