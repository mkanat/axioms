"""Prepare anonymous lookups. Omit every token after x in a continuation request."""

from __future__ import annotations

import json
from collections import Counter
from itertools import chain
from typing import TYPE_CHECKING, NamedTuple

from ai.training.lexicon.observations.senses.assign import selected
from ai.training.lexicon.observations.senses.cases import examples
from ai.training.lexicon.observations.senses.propose import frames
from ai.training.lexicon.observations.senses.screen import WORK, ids

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.lexicon.observations.senses.cases import Example


class Ask(NamedTuple):
    """One word used as zero and visible token positions, without the answer."""

    origin: str
    prefix: bool
    omit: str
    context: tuple[str, ...]

    @property
    def visible(self) -> int:
        """Number of alphabetic column observations."""
        return sum(w.isalpha() for w in self.context)


def ask(item: Example, origin: str, *, prefix: bool) -> Ask:
    """Construct the visible columns from a prefix or an example."""
    pivot = item.pivot
    before = item.tokens[max(0, pivot - 6) : pivot]
    after = [] if prefix else item.tokens[pivot + 1 : pivot + 7]
    context = [""] * (6 - len(before)) + before + after + [""] * (6 - len(after))
    omit = item.head if not prefix and origin != item.head else ""
    return Ask(origin, prefix, omit, tuple(context))


def material() -> dict[int, Example]:
    """Read only the texts chosen before positional scoring."""
    required = {n for _, _, row in selected() for n in (row.first, row.second)}
    kept = {n: item for n, item in examples() if n in required}
    if kept.keys() != required:
        raise ValueError("Missing example")
    return kept


def queries(kept: dict[int, Example]) -> Iterator[Ask]:
    """Include all first choices, all controls and all pair orientations."""
    choices = frames()
    for _, x, item in selected():
        prefix = item.arm == "continue"
        if prefix:
            origins = {x, *chain.from_iterable(choices[x])}
        else:
            origins = {x, item.y, item.z} - {""}
        for n in (item.first, item.second):
            for name in sorted(origins):
                yield ask(kept[n], name, prefix=prefix)


def codes(items: list[Ask]) -> dict[str, int]:
    """Keep only training IDs and new IDs for unobserved spellings."""
    vocab: set[str] = set()
    for q in items:
        vocab.update((q.origin, q.omit, *q.context))
    return ids(vocab)


def questions() -> dict[Ask, int]:
    """Rebuild the association between visible contexts and anonymous IDs."""
    result: dict[Ask, int] = {}
    with (WORK / "lookup.jsonl").open(encoding="utf-8") as f:
        for i, line in enumerate(f):
            name, prefix, omit, context = json.loads(line)
            result[Ask(name, prefix, omit, tuple(context))] = i
    return result


def write() -> None:
    """Encode one line per distinct origin and visible context."""
    items = sorted(set(queries(material())))
    known = codes(items)
    if known[""] != 0:
        raise ValueError("Incorrect boundary ID")
    n: Counter[str] = Counter()
    with (
        (WORK / "lookup.jsonl").open("w", encoding="utf-8") as key,
        (WORK / "questions.tsv").open("w", encoding="ascii") as requests,
    ):
        for i, q in enumerate(items):
            print(json.dumps(q, ensure_ascii=False), file=key)
            n["prefix" if q.prefix else "full"] += 1
            mask = sum(1 << j for j, w in enumerate(q.context) if w.isalpha())
            print(
                i,
                int(q.prefix),
                known[q.origin],
                known[q.omit],
                mask,
                *(known[w] for w in q.context),
                sep="\t",
                file=requests,
            )
    print(len({q.origin for q in items}), "origins", dict(n), "requests")


if __name__ == "__main__":
    write()
