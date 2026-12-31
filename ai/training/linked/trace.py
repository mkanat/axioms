"""Show the two origins behind each aligned piece of an utterance."""

from __future__ import annotations

import argparse
from fractions import Fraction
from functools import cache
from typing import TYPE_CHECKING

from ai.training.corpus.encyclopedia import tokenize
from ai.training.corpus.tatoeba import DEST
from ai.training.linked.measure import Reader, chunks, observe, required, split
from ai.training.linked.questions import holes, utterances

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.linked.questions import Words

type Alignment = tuple[tuple[Words, Words], ...]


def explain(reader: Reader, a: Words, b: Words) -> tuple[Fraction, Alignment]:
    """Reconstruct a maximizing alignment independently from the displayed scores."""
    x, y = tuple(chunks(a, b)), tuple(chunks(b, a))

    @cache
    def best(i: int, j: int) -> tuple[Fraction, Alignment]:
        if i == 0 or j == 0:
            return Fraction(), ()
        winner = max(best(i - 1, j), best(i, j - 1))
        for u in x[i - 1]:
            for v in y[j - 1]:
                similarity = reader.match(u, v)
                if similarity:
                    score, history = best(i - len(u), j - len(v))
                    winner = max(
                        winner,
                        (score + min(len(u), len(v)) * similarity, (*history, (u, v))),
                    )
        return winner

    return best(len(x), len(y))


def trace(reader: Reader, a: Words, b: Words) -> Iterator[str]:
    """Display observed counts and up to three shared contexts for each match."""
    words = {v: k for k, v in reader.vocab.items()}
    strength, pairs = explain(reader, a, b)
    scores = reader.one(a, b)
    if scores["pieces"] != strength:
        raise ValueError("Witness alignment disagrees with the score")
    yield f"{' '.join(b)}    pieces = {float(strength):.6f}    single words = {float(scores['both']):.6f}"
    for u, v in pairs:
        left, right = reader.records[u].contexts, reader.records[v].contexts
        shared = left & right
        names = sorted((words[x], words[y]) for x, y in map(split, shared))
        examples = " | ".join(f"{x} ___ {y}" for x, y in names[:3])
        yield f"  {' '.join(u)} ~ {' '.join(v)}    {len(shared)}/{len(left) + len(right) - len(shared)}    {examples}"


def main() -> None:
    """Accept arbitrary English, or comma-separated groups of Tatoeba test IDs."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("texts", nargs="+")
    parser.add_argument("--ids", action="store_true")
    args = parser.parse_args()
    groups: list[list[Words]] = []
    if args.ids:
        rows = utterances("test")
        for text in args.texts:
            ids = list(map(int, text.split(",")))
            groups.append([rows[k].words for k in ids])
            print(", ".join(f"{k} ({rows[k].owner})" for k in ids))
    else:
        groups.append([tuple(tokenize(t).casefold().split()) for t in args.texts])
    targets: set[Words] = set()
    for prompt, *options in groups:
        if len(options) < 2:
            parser.error("Supply a prompt and at least two alternatives")
        for b in options:
            targets.update(required(prompt, b))
            targets.update(required(b, prompt))
    with (DEST / "train.txt").open(encoding="utf-8") as source:
        reader = Reader(*observe(source, targets))
    for prompt, *options in groups:
        print("Prompt", " ".join(prompt))
        if len({(holes(prompt, b), holes(b, prompt)) for b in options}) != 1:
            print("Unequal literal matches make these scores exploratory.")
        for answer in options:
            print(*trace(reader, prompt, answer), sep="\n")


if __name__ == "__main__":
    main()
