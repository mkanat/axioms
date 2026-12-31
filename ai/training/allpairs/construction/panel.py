"""Make controlled rewrite exercises with a real training source and a new first word."""

from __future__ import annotations

import argparse
from collections import Counter
from itertools import combinations
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT, Index
from ai.training.utterances.changes import load
from ai.training.utterances.observe import DATA, MARKS, simple

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.utterances.observe import Words

DEST = ROOT / "allpairs" / "construction"


class Target(NamedTuple):
    """Represent a held-out row by its split-local offset and training vocabulary."""

    number: int
    words: Words


def targets(index: Index, split: str) -> dict[int, list[Target]]:
    """Take the first eligible simple utterance per linked component."""
    panels: dict[int, list[Target]] = {n: [] for n in range(7, 11)}
    seen: set[str] = set()
    with (
        (DATA / f"{split}.txt").open(encoding="utf-8") as rows,
        (DATA / f"{split}.groups").open(encoding="utf-8") as groups,
    ):
        for i, (line, group) in enumerate(zip(rows, groups, strict=True)):
            tokens = line.split()
            size = len(tokens) - 1
            if group in seen or size not in panels or tokens[-1] not in MARKS:
                continue
            if not all(w[0].isalnum() for w in tokens[:-1]):
                continue
            seen.add(group)
            panels[size].append(Target(i, tuple(index.encode(tokens))))
    return panels


def prompts(
    rows: list[tuple[int, Words]],
    queries: list[Target],
    size: int,
    strength: Counter[tuple[int, int]],
) -> Iterator[tuple[int, int, int]]:
    """Match every possible three-hole frame after the initial substitution."""
    best: dict[tuple[int, int], tuple[int, int]] = {}
    for a, b, c in combinations(range(1, size), 3):
        frames: dict[Words, list[Target]] = {}
        for q in queries:
            w = q.words
            key = w[1:a] + w[a + 1 : b] + w[b + 1 : c] + w[c + 1 :]
            frames.setdefault(key, []).append(q)
        for number, row in rows:
            key = row[1:a] + row[a + 1 : b] + row[b + 1 : c] + row[c + 1 :]
            for q in frames.get(key, ()):
                w = q.words
                support = strength.get((row[0], w[0]))
                if support is None:
                    continue
                changes = (row[a] != w[a]) + (row[b] != w[b]) + (row[c] != w[c])
                choice = (q.number, changes)
                rank = (support, -number)
                if rank > best.get(choice, (0, 0)):
                    best[choice] = rank
    for (target, edits), (_, negative) in sorted(best.items()):
        yield target, -negative, edits


def build(split: str) -> None:
    """Store only row numbers and the stratum for auditing."""
    index = Index(DATA / "index")
    strength: Counter[tuple[int, int]] = Counter()
    for (x, y, u, _), vote in load("after").items():
        if u != vote.word:
            strength[(x, y)] += vote.count
    DEST.mkdir(parents=True, exist_ok=True)
    with (DEST / f"{split}.tsv").open("w", encoding="utf-8") as output:
        for size, queries in targets(index, split).items():
            rows = simple(index, size)
            counts: Counter[int] = Counter()
            for target, donor, edits in prompts(rows, queries, size, strength):
                print(target, donor, edits, sep="\t", file=output)
                counts[edits] += 1
            print(size, len(rows), len(queries), sorted(counts.items()), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    build(parser.parse_args().split)
