"""Check new open-text matches against whole raw introductions."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import Index
from ai.training.name_endings.after_name import prompts
from ai.training.name_endings.forms import OUT, SOURCE
from ai.training.name_endings.prompts import MAX_SIZE
from ai.training.name_endings.successor import references
from ai.training.name_endings.transfer import ALL, compare

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.name_endings.gaps import Span


class Success(NamedTuple):
    """One or more writers recovered an apparently new string."""

    page: str
    kind: str
    target: str
    methods: list[str]


def matches(index: Index, split: str, cap: int) -> Iterator[Success]:
    """Take the same exact matches as the open-text scorer, excluding End."""
    with (
        (OUT / f"{split}-{cap}.slots").open(encoding="utf-8") as rows,
        (OUT / f"{split}.keys").open(encoding="utf-8") as labels,
    ):
        for row, line, (name, _), key in zip(
            rows,
            labels,
            prompts(index, split, cap),
            references(index, split),
            strict=True,
        ):
            if key.group != "mention":
                continue
            outputs = compare(name, row)
            requests: dict[str, Span] = {}
            if len(key.title) > 1:
                requests["through"] = key.following[: len(key.title)]
            if len(key.following) >= MAX_SIZE:
                requests["six"] = key.following[:MAX_SIZE]
                requests["suffix"] = key.following[:MAX_SIZE]
            for kind, truth in requests.items():
                if not truth[-1]:
                    continue
                correct = [
                    method
                    for method, pred in outputs.items()
                    if pred[: len(truth)] == truth
                ]
                target = truth if kind == "suffix" else (name[0], *truth)
                if correct and not index.contains(target):
                    text = " ".join(index.words[i] for i in target)
                    yield Success(line.split("\t")[0], kind, text, correct)


def lexical(text: str) -> str:
    """Strip tokens with no letters or numbers and retain all internal symbols."""
    return " ".join(w for w in text.split() if any(c.isalnum() for c in w))


def check(
    rows: Iterable[str], targets: set[str], anchors: dict[str, list[str]]
) -> dict[str, str]:
    """Verify absence and search for isolated punctuation changes or reuse."""
    reduced = {k: lexical(k) for k in targets}
    required = {k: set(t.split()) for k, t in reduced.items()}
    result = dict.fromkeys(targets, "separate")
    pivots = set(anchors)
    for line in rows:
        text = line.casefold().strip()
        present = set(text.split())
        for key in pivots.intersection(present):
            for item in anchors[key]:
                if not required[item].issubset(present):
                    continue
                if f" {item} " in f" {text} ":
                    raise ValueError("Index missed a literal match")
                if result[item] != "punctuation":
                    result[item] = (
                        "punctuation"
                        if f" {reduced[item]} " in f" {lexical(text)} "
                        else "same"
                    )
    return result


def scan(index: Index, split: str, cap: int) -> None:
    """Scan every line independently of the occurrence index."""
    records = list(matches(index, split, cap))
    anchors: dict[str, list[str]] = defaultdict(list)
    unique = {r.target for r in records}
    for text in sorted(unique):
        word = min(lexical(text).split(), key=lambda x: index.frequency(index.ids[x]))
        anchors[word].append(text)
    with (SOURCE / "train.txt").open(encoding="utf-8") as lines:
        status = check(lines, unique, anchors)
    groups: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    for r in records:
        outcome = status[r.target]
        groups[(r.kind, outcome)].update(r.methods)
        print(r.page, r.kind, outcome, r.target, " ".join(r.methods), sep="\t")
    print("scope evidence", *ALL)
    for key, counts in sorted(groups.items()):
        print(*key, *(counts[k] for k in ALL))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("--limit", type=int, default=2048)
    args = parser.parse_args()
    scan(Index(SOURCE / "index"), args.split, args.limit)
