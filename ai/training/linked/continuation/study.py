"""Write all predictions from visible text before reading any continuation labels."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.corpus.tatoeba import DEST, digest
from ai.training.linked.continuation.panel import OUT, prompts
from ai.training.linked.continuation.run import Catalog, continue_from

if TYPE_CHECKING:
    from ai.training.linked.questions import Words


def origins(visible: set[Words]) -> dict[Words, Counter[str]]:
    """Read the column immediately after each supplied beginning in training."""
    lengths = sorted({len(p) for p in visible})
    observed: dict[Words, Counter[str]] = defaultdict(Counter)
    with (DEST / "train.txt").open(encoding="utf-8") as stream:
        for line in stream:
            words = line.casefold().split()
            for k in lengths:
                if k < len(words) and (start := tuple(words[:k])) in visible:
                    observed[start][words[k]] += 1
    return observed


def generate(part: str, widths: list[int]) -> None:
    """Accept first utterances and prefixes only, retaining the original witnesses."""
    book = Catalog()
    starts = {t.prefix for k in widths for t in prompts(part, k)}
    modal = origins(starts)
    for k in widths:
        path = OUT / f"{part}-{k}.jsonl"
        with path.open("w", encoding="utf-8") as stream:
            for question in prompts(part, k):
                result = continue_from(book, question)
                column = modal[question.prefix]
                outcome = {
                    "input": question,
                    "endings": result.guesses,
                    "after": column.most_common(1)[0][0] if column else "",
                    "steps": [
                        (x.x, x.y, x.count, str(x.coverage), x.local)
                        for x in result.assignment.steps
                    ]
                    if result.assignment
                    else [],
                    "moves": result.moves,
                    "candidates": sorted(result.candidates),
                }
                print(
                    json.dumps(outcome, sort_keys=True, ensure_ascii=False), file=stream
                )
        print(path, digest(path), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=["dev", "test"])
    parser.add_argument("widths", type=int, nargs="*", default=[1, 2, 3])
    args = parser.parse_args()
    generate(args.part, args.widths)
