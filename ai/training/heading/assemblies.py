"""Inspect the exact pairs when the interval and both output positions change."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from contextlib import ExitStack
from typing import NamedTuple

from ai.training.heading.novelty import absent
from ai.training.heading.score import records
from ai.training.heading.validation import WORK
from ai.training.heading.writer import Writer

MODES = ("start", "edge")


class Success(NamedTuple):
    """A short line and the given first three tokens both match exactly."""

    mode: str
    key: str
    page: str
    words: str
    all_in_lead: bool
    whole_in_lead: bool
    fresh: bool


def recover(split: str) -> list[Success]:
    """Recover the visible lead and check the prompt ID for every scored position."""
    result: list[Success] = []
    with ExitStack() as stack:
        files = [
            stack.enter_context(
                (WORK / mode / f"holding.{split}.jsonl").open(encoding="utf-8")
            )
            for mode in MODES
        ]
        for t, _ in records(Writer(), split):
            h = t.outcome.line
            words = " ".join(t.outcome.after[:3])
            for mode, stream in zip(MODES, files, strict=True):
                page, cut, proposals = json.loads(next(stream))
                if (page, cut) != (t.page, t.cut):
                    raise ValueError("Unequal coverage")
                for key, reply in proposals.items():
                    if not h or reply != [h, words]:
                        continue
                    lead = tuple(s.casefold() for s in t.prompt.lead)
                    parts = tuple(words.casefold().split())
                    result.append(
                        Success(
                            mode,
                            key,
                            page,
                            words.casefold(),
                            all(s in lead for s in parts),
                            any(parts == lead[i : i + 3] for i in range(len(lead))),
                            not t.outcome.repeated_span,
                        )
                    )
    return result


def audit(split: str) -> None:
    """Score unseen body spellings, prompt copies and exact direction per page."""
    items = recover(split)
    missing = absent({s.words for s in items})
    results: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    pages: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    for s in items:
        row = results[(s.mode, s.key)]
        row["exact"] += 1
        row["in_lead"] += s.whole_in_lead
        row["absent"] += s.words in missing
        row["alone"] += s.words in missing and not s.all_in_lead
        row["fresh"] += s.words in missing and not s.all_in_lead and s.fresh
        pages[(s.mode, s.key)][s.page] += 1
    for (mode, key), table in sorted(results.items()):
        other, after = pages[(mode, key)], pages[(mode, "after")]
        table["more"] = len(other - after)
        table["less"] = len(after - other)
        print(mode, key, dict(table))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    audit(parser.parse_args().split)
