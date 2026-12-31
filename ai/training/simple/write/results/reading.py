"""Inspect the sealed invention panel at the opening word and complete-reply levels."""

from __future__ import annotations

from collections import Counter
from pathlib import Path

from ai.training.simple.write.recurrence.long import drafts
from ai.training.simple.write.recurrence.panel import (
    READERS,
    ballots,
    combine,
    options,
    sheet,
)
from ai.training.simple.write.recurrence.run import OUT, invented

HERE = Path(__file__).parents[1] / "recurrence"


def readers() -> None:
    """Count disagreements on distinct displays before pooling identical methods."""
    data = options()
    sheets = [sheet(r, data)[1] for r in READERS]
    first, second = (
        ballots(HERE / f"{r}.answers.tsv", rows)
        for r, rows in zip(READERS, sheets, strict=True)
    )
    if first.keys() != second.keys():
        raise ValueError("Readers saw different displays")
    distinct = len(
        {(candidate.source, candidate.opening) for candidate in data.values()}
    )
    print(distinct, "distinct prompts")
    print(len(first), "distinct rated replies")
    print(sum(x != second[k] for k, x in first.items()), "with any disagreement")
    print(
        sum(combine(x)[-1] and combine(second[k])[-1] for k, x in first.items()),
        "both found useful",
    )


def first_words() -> None:
    """Count exact repetition opportunities in the two prespecified groups of six."""
    prompts = invented()
    hits: Counter[tuple[str, bool]] = Counter()
    denied: Counter[str] = Counter()
    for page, _, m, answer in drafts(OUT / "invented.free.tsv"):
        p = prompts[page]
        if p.panel == "repeat":
            hits[(m, p.i <= 6)] += answer.words[:1] == p.ending[:1]
            denied[m] += not answer.words and answer.stop == "pass"
    print("method   in_source_twice  in_source_less  immediate_pass")
    for m in sorted(denied):
        print(m, hits[(m, True)], hits[(m, False)], denied[m], sep="\t")


if __name__ == "__main__":
    readers()
    first_words()
