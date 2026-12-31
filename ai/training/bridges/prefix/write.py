"""Write every prediction from a prefix before comparing it with the author."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.bridges.compare import partner
from ai.training.bridges.prefix.align import Archive, Origin
from ai.training.bridges.prefix.requests import WORK, source, tasks
from ai.training.bridges.sets import read

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence
    from pathlib import Path

    from ai.training.bridges.prefix.align import Tail
    from ai.training.bridges.prefix.requests import Request
    from ai.training.bridges.sets import Words


class Prompt(NamedTuple):
    """All the information allowed for a completion."""

    visible: Tail
    alternatives: tuple[int, ...]

    @classmethod
    def make(
        cls, archive: Archive, group: Words, i: int, words: Sequence[str]
    ) -> Prompt:
        """List the learned partner first and then the two other possible partners."""
        if words[-1] != group.words[i] or len(words) < 2:
            raise ValueError("Wrong last Mass")
        order = (group.winner, *(k for k in range(3) if k != group.winner))
        codes = tuple(archive.table.encode(words))
        donors = tuple(archive.table.ids[group.words[partner(k, i)]] for k in order)
        return cls(codes, donors)

    def conditions(self) -> Iterator[tuple[str, Tail]]:
        """Try each donor and their union against the unchanged prefix."""
        for j, donor in enumerate(self.alternatives):
            yield str(j), (donor,)
        yield "all", self.alternatives


def complete(origin: Origin, p: Prompt, limit: int) -> dict[str, Tail]:
    """Every origin is a spelling in the visible prompt or the permitted training set."""
    guesses = {
        rule: tuple(origin.grow(p.visible, (), rule, limit))
        for rule in ("last", "earlier", "keep")
    }
    reversed_prior = (*reversed(p.visible[:-2]), *p.visible[-2:])
    guesses["backward"] = tuple(origin.grow(reversed_prior, (), "earlier", limit))
    for name, donors in p.conditions():
        for rule in ("boost", "align", "concur"):
            key = rule + name
            guesses[key] = tuple(origin.grow(p.visible, donors, rule, limit))
        guesses["swap" + name] = swap(origin, p, donors, guesses["earlier"], limit)
    return guesses


def swap(origin: Origin, p: Prompt, donors: Tail, fallback: Tail, limit: int) -> Tail:
    """Transfer the whole ending after u y, even when x never took those positions."""
    body: Tail = ()
    retained = True
    for _ in range(limit):
        tally: Counter[int] = Counter()
        for y in donors:
            tally.update(origin.archive.borrowed(p.visible[-2], y, body, ()))
        if not tally:
            if body:
                raise ValueError("A borrowed ending lost its source")
            return fallback
        direct: Counter[int] = origin.unbroken(body)[0] if retained else Counter()
        z = max(tally, key=lambda w: (tally[w], direct[w], -w))
        body = (*body, z)
        if not z:
            break
        retained = bool(direct[z])
    return body


def openings(items: Sequence[Request]) -> dict[str, list[int]]:
    """Group the prompts by x to collect its exact witnesses just once."""
    groups: dict[str, list[int]] = defaultdict(list)
    for i, query in enumerate(items):
        groups[query.words[-1]].append(i)
    return dict(groups)


def path(corpus: str, split: str) -> Path:
    """Name the file containing predictions and no reference suffix."""
    return WORK / f"{corpus}.{split}.jsonl"


def write(corpus: str, split: str, limit: int) -> None:
    """Store the predictions in their original order for a second pass."""
    table = Archive.open()
    if limit != 6:
        raise ValueError("The scoring horizons require exactly six steps")
    groups = read()
    counts: Counter[str] = Counter()
    items = list(tasks(source(corpus), split, counts))
    sorted_groups = openings(items)
    print(dict(counts), len(sorted_groups), flush=True)
    records = [""] * len(items)
    for j, (x, requests) in enumerate(sorted_groups.items(), 1):
        origin = Origin(table, table.table.ids[x])
        for i in requests:
            q = items[i]
            g = groups[q.group]
            p = Prompt.make(table, g, q.last, q.words)
            found = tuple(
                len(table.table.witnesses((p.visible[-2], table.table.ids[w]), 2))
                for w in g.words
            )
            if found != q.support or found[q.last]:
                raise ValueError("Inconsistent counts for newly placed Masses")
            step = origin.extend(p.visible[:-2], ())
            results = complete(origin, p, limit)
            records[i] = json.dumps(
                [q.row, q.cut, p, step.length, results], separators=(",", ":")
            )
        origin.close()
        if j % 100 == 0:
            print(j, x, flush=True)
    path(corpus, split).write_text("\n".join(records) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", default="dev", choices=("dev", "test"))
    parser.add_argument("--corpus", default="pg19")
    args = parser.parse_args()
    write(args.corpus, args.split, 6)
