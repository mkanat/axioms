"""Keep the earlier assignment questions and add a fresh mixed-source check."""

from __future__ import annotations

import json
from collections import Counter
from itertools import groupby, product
from typing import TYPE_CHECKING

from ai.training.lexicon.observations.senses.assign import Choice, copies, frequencies
from ai.training.lexicon.observations.senses.fresh import ORDER, flags, sites
from ai.training.lexicon.observations.senses.questions import ask, codes
from ai.training.lexicon.observations.senses.support import Trial, cases

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.lexicon.observations.senses.cases import Example

type Study = tuple[str, bool, Trial]


def mixed() -> Iterator[Study]:
    """Check two exclusive named partners across different source types."""
    overlap = flags()
    kept: dict[int, Example] = {}
    tally: Counter[str] = Counter()
    for i, site in sites():
        if site.panel == "mixed":
            tally[site.example.kind] += 1
            if overlap[i].kept:
                kept[i] = site.example
                tally["kept_" + site.example.kind] += 1
    print("mixed", dict(tally))
    counts = frequencies({w for item in kept.values() for w in (item.head, *item.menu)})
    chosen: dict[str, tuple[tuple[str, str], Choice]] = {}
    for _, group in groupby(kept, key=lambda i: kept[i].entry):
        items = list(group)
        first = [i for i in items if kept[i].kind == "example"]
        other = [i for i in items if kept[i].kind == "quotation"]
        for i, j in product(first, other):
            a, b = kept[i], kept[j]
            x = a.head
            if (
                not counts[x]
                or a.sense == b.sense
                or a.gloss == b.gloss
                or a.tokens == b.tokens
            ):
                continue
            absent = {x, *a.tokens, *b.tokens}
            for y, z in product(a.menu, b.menu):
                if y != z and {y, z}.isdisjoint(absent) and counts[y] and counts[z]:
                    choice = Choice("both", i, j, y, z)
                    value = (choice.rank(a, b), choice)
                    if x not in chosen or chosen[x] > value:
                        chosen[x] = value
    for x in sorted(chosen):
        _, row = chosen[x]
        yield (
            "mixed",
            overlap[row.first].strict and overlap[row.second].strict,
            Trial(row, kept[row.first], kept[row.second]),
        )


def questions() -> Iterator[Study]:
    """Reuse every earlier named exchange without selecting on the answers."""
    flags = copies()
    for t in cases():
        yield t.a.kind, flags[t.row.first].strict and flags[t.row.second].strict, t
    yield from mixed()


def write() -> None:
    """Present partner and context combinations in a fixed anonymous order."""
    ORDER.mkdir(parents=True, exist_ok=True)
    all_items = list(questions())
    counts = Counter((source, t.row.arm) for source, _, t in all_items)
    for key, n in sorted(counts.items()):
        print(*key, n)
    requests = sorted(
        {
            ask(e, y, prefix=False)
            for _, _, t in all_items
            for e in [t.a, t.b]
            for y in t.partners
        }
    )
    known = codes(requests)
    table = {q: i for i, q in enumerate(requests)}
    with (ORDER / "questions.tsv").open("w", encoding="ascii") as f:
        for i, q in enumerate(requests):
            mask = sum(1 << j for j, w in enumerate(q.context) if w.isalpha())
            print(
                i,
                known[q.origin],
                mask,
                *(known[w] for w in q.context),
                sep="\t",
                file=f,
            )
    with (ORDER / "key.jsonl").open("w", encoding="utf-8") as f:
        for source, strict, t in all_items:
            queries = [
                [table[ask(e, y, prefix=False)] for y in t.partners] for e in (t.a, t.b)
            ]
            print(
                json.dumps(
                    [
                        source,
                        t.row.arm,
                        t.head,
                        *[t.row.first, t.row.second],
                        strict,
                        queries,
                    ]
                ),
                file=f,
            )
    print(len(requests), "anonymous queries")


if __name__ == "__main__":
    write()
