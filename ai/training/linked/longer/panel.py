"""Stop a supplied target immediately after its first changed word."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.corpus.prepare import number
from ai.training.corpus.tatoeba import DEST, digest
from ai.training.linked.continuation.movement import difference
from ai.training.linked.continuation.panel import OUT as CONT
from ai.training.linked.continuation.panel import Prompt, Reference, eligible, previous
from ai.training.linked.longer.collect import OUT
from ai.training.linked.questions import labels, utterances

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.linked.questions import Pair, Table, Words


def old_groups(part: str, rows: Table) -> set[int]:
    """Remove all components of the first two studies, at every width."""
    seen = previous(part, rows)
    for k in (1, 2, 3):
        with (CONT / f"{part}-{k}.ids").open(encoding="utf-8") as data:
            seen.update(int(line.split()[1]) for line in data)
    return seen


def links(part: str) -> dict[str, list[Pair]]:
    """Separate pairs based on a single corroborating language."""
    panels = labels(part)
    with (DEST / f"{part}.links").open(encoding="utf-8") as data:
        panels["single"] = [
            (int(a), int(b))
            for a, b, d, n in map(str.split, data)
            if d == "0" and n == "1"
        ]
    return panels


def choose(rows: Table, edges: list[Pair], seen: set[int]) -> Iterator[Reference]:
    """Select one eligible directed prompt per remaining component."""
    options: dict[tuple[int, Words], set[int]] = defaultdict(set)
    for left, right in edges:
        if rows[left].group in seen:
            continue
        for a, b in ((left, right), (right, left)):
            x, y = rows[a].words, rows[b].words
            width = difference(x, y) + 1
            if eligible(x, y, width):
                options[(a, y[:width])].add(b)
    used = set(seen)
    for a, p in sorted(options, key=lambda key: number("pick " + repr(key))):
        group = rows[a].group
        if group in used:
            continue
        used.add(group)
        yield Reference(
            Prompt(rows[a].words, p), group, a, tuple(sorted(options[(a, p)]))
        )


def build(part: str) -> None:
    """Write a visible prompt list separately from evaluation metadata."""
    rows = utterances(part)
    seen = old_groups(part, rows)
    count: Counter[str] = Counter()
    OUT.mkdir(parents=True, exist_ok=True)
    visible = OUT / f"{part}.txt"
    longer = OUT / f"{part}-two.txt"
    labels_file = OUT / f"{part}.ids"
    with (
        visible.open("w", encoding="utf-8") as data,
        longer.open("w", encoding="utf-8") as paired,
        labels_file.open("w", encoding="utf-8") as key,
    ):
        for name, pairs in links(part).items():
            for question in choose(rows, pairs, seen):
                a, p = question.prompt
                print(" ".join(a), " ".join(p), sep="\t", file=data)
                unique = {rows[i].words for i in question.options}
                cut = len(p) + 2
                y = next(iter(unique))
                if (
                    len(unique) == 1
                    and all(w[0].isalnum() for w in y[len(p) : cut])
                    and any(w[0].isalnum() for w in y[cut:])
                ):
                    print(" ".join(a), " ".join(y[:cut]), sep="\t", file=paired)
                    count[name + "_two"] += 1
                else:
                    print(file=paired)
                print(
                    name,
                    question.group,
                    question.source_id,
                    *question.options,
                    sep="\t",
                    file=key,
                )
                count[name] += 1
    print(len(seen), count, digest(visible))


def prompts(part: str) -> Iterator[tuple[Prompt, Words]]:
    """Read each main prompt and its optional longer beginning."""
    with (
        (OUT / f"{part}.txt").open(encoding="utf-8") as data,
        (OUT / f"{part}-two.txt").open(encoding="utf-8") as paired,
    ):
        for line, extra in zip(data, paired, strict=True):
            a, p = line.split("\t")
            query = Prompt(tuple(a.split()), tuple(p.split()))
            if difference(*query) != len(query.prefix) - 1:
                raise ValueError("Wrong cutoff")
            rest = ()
            if extra.strip():
                a2, p2 = extra.split("\t")
                given = tuple(p2.split())
                if a2 != a or given[:-2] != query.prefix:
                    raise ValueError("Unmatched longer prefix")
                rest = given[-2:]
            yield query, rest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=["dev", "test"])
    build(parser.parse_args().part)
