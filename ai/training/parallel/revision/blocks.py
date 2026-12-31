"""Read several sentence records as one example with a reporting line."""

from __future__ import annotations

import argparse
from collections import Counter
from itertools import chain
from typing import TYPE_CHECKING, NamedTuple

from ai.training.parallel.align import (
    best,
    candidates,
    replace,
    split_rows,
    tokenize,
    winners,
)
from ai.training.parallel.compose import changes

if TYPE_CHECKING:
    from ai.training.parallel.align import Row

# The earlier prompt experiment observed these final marks in Brown training.
ENDS = {".", "?", "!", ";"}
type Block = tuple[Row, ...]


class Example(NamedTuple):
    """A possible report, the records that lead to it, and the current request."""

    past: Block
    visible: Row
    ending: Row
    current: Block
    prefix: Row


def split(text: str) -> tuple[list[Row], Row]:
    """Keep mark positions while dividing the exposed text into records."""
    rows = []
    pieces = text.split("|")
    for part in pieces[:-1]:
        clauses, last = split_rows(tokenize(part), ENDS)
        rows.extend(clauses)
        if last:
            rows.append(last)
    clauses, prefix = split_rows(tokenize(pieces[-1]), ENDS)
    return rows + clauses, prefix


def examples(text: str) -> list[Example]:
    """Use the earlier aligned endings as boundaries between examples."""
    history, prefix = split(text)
    matches = best(list(candidates(history, prefix)), ordered=True)
    if not matches:
        return []
    tail = tuple(history[matches[-1].index + 1 :])
    before = 0
    result = []
    for m in matches:
        row = history[m.index]
        result.append(
            Example(
                tuple(history[before : m.index]),
                row[: m.cut],
                row[m.cut :],
                tail,
                prefix,
            )
        )
        before = m.index + 1
    return result


def flat(rows: Block) -> Row:
    """Treat a block of records as one Collection."""
    return tuple(chain.from_iterable(rows))


def project(ex: Example, *, separate: bool) -> Row:
    """Try either a single alignment or one per corresponding record."""
    if separate and len(ex.past) == len(ex.current):
        swaps = changes(ex.visible, ex.prefix)
        for a, b in zip(ex.past, ex.current, strict=True):
            swaps.update(changes(a, b))
    else:
        swaps = changes(flat(ex.past) + ex.visible, flat(ex.current) + ex.prefix)
    return replace(ex.ending, swaps)


def rank(ex: Example) -> dict[str, int]:
    """Compare evidence with changed granularity and identical endings."""
    old, new = flat(ex.past), flat(ex.current)
    return {
        "uniform": 0,
        "bag": (Counter(old) & Counter(new)).total(),
        "signed": sum(
            x == y
            for a, b in ((old, new), (old[::-1], new[::-1]))
            for x, y in zip(a, b, strict=False)
        ),
        "whole": (Counter(ex.past) & Counter(ex.current)).total(),
        "ordered": sum(
            x == y for x, y in zip(ex.past[::-1], ex.current[::-1], strict=False)
        ),
    }


def decide(records: list[Example]) -> dict[str, list[Row]]:
    """Give every equally aligned source a single vote."""
    offers = [
        (project(ex, separate=False), project(ex, separate=True), rank(ex))
        for ex in records
    ]
    results = {"copy": winners([r.ending for r in records])}
    for rule in ("uniform", "bag", "signed", "whole", "ordered"):
        high = max((scores[rule] for _, _, scores in offers), default=0)
        results[rule] = winners([x for x, _, s in offers if s[rule] == high])
        results["split_" + rule] = winners([y for _, y, s in offers if s[rule] == high])
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("text")
    args = parser.parse_args()
    rows = examples(args.text)
    for item in rows:
        print("Report", " ".join(item.visible + item.ending))
        print("Earlier records", [" ".join(x) for x in item.past])
        print("Proposal", " ".join(project(item, separate=False)), rank(item))
    for method, answers in decide(rows).items():
        print(method, [" ".join(z) for z in answers])
