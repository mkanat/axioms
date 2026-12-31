"""Audit overlap and changes in recovery on saved word-boundary predictions."""

from __future__ import annotations

import argparse
from collections import Counter
from itertools import accumulate, pairwise

from ai.training.wordspaces import run


def intervals(row: run.Row) -> set[tuple[int, int]]:
    """Count each run at its own position, even if its spelling repeats."""
    return set(pairwise(accumulate(map(len, row), initial=0)))


def coverage(gold: list[run.Row], after: list[run.Row], duplicates: set[bytes]) -> None:
    """Count exact long rows and score words outside duplicate rows."""
    word_counts = run.Counts()
    repeated = exact = long = 0
    for row, final in zip(gold, after, strict=True):
        if b"".join(row) in duplicates:
            repeated += 1
        else:
            word_counts.add(
                len(intervals(final) & intervals(row)), len(final), len(row)
            )
        if len(row) >= 20:
            long += 1
            exact += row == final
    print(repeated, "repeated rows, remaining words", word_counts.show())
    print(f"Entire row of at least 20 words {exact}/{long}")


def horse(split: str) -> None:
    """Trace the Books demo back to the positions that supplied its answer."""
    directory = run.WORK / "books" / split
    counts: Counter[bytes] = Counter()
    jump = their = 0
    rows = run.projected(directory / "units")
    supplied = run.projected(run.ROOT / "books/train.txt")
    for units, gold in zip(rows, supplied, strict=True):
        for i in range(2, len(units)):
            if units[i - 2 : i] != (b"over", b"the"):
                continue
            counts[units[i]] += 1
            jump += i >= 3 and units[i - 3] == b"jump" and units[i] == b"side"
            if units[i] == b"ir":
                end = sum(map(len, units[: i + 1]))
                their += (end - 5, end) in intervals(gold)
    body = (directory / "train.letters").read_bytes()
    print("Direct jumpedoverthe witnesses", body.count(b"jumpedoverthe"))
    print(
        "Followers of over the", counts.total(), "positions,", len(counts), "distinct"
    )
    print("Leading counts", counts.most_common(3))
    print("jump over the side", jump, "and the ir from their", their)


def audit(corpus: str, split: str) -> None:
    """Check exact repeated rows and the support limit of whole-unit revision."""
    directory = run.WORK / corpus / split
    gold = list(run.projected(run.ROOT / corpus / f"{split}.txt"))
    raw = {b"".join(row) for row in gold if row}
    with (directory / "train.letters").open("rb") as training:
        duplicates = raw.intersection(line.rstrip(b"\n") for line in training)
    missing = set((directory / "spellings").read_bytes().split())
    absent = missing - set((directory / "found").read_bytes().split())
    before = list(run.projected(directory / "repeat4"))[: len(gold)]
    after = list(run.projected(directory / "revised"))[: len(gold)]
    print(corpus, split)
    coverage(gold, after, duplicates)
    types: Counter[bytes] = Counter()
    correct: Counter[bytes] = Counter()
    losses = 0
    for row, initial, final in zip(gold, before, after, strict=True):
        old, new = intervals(initial), intervals(final)
        for word, span in zip(row, sorted(intervals(row)), strict=True):
            if word not in absent:
                continue
            types[word] += 1
            correct[word] += span in new
            if span in new and span not in old:
                raise ValueError("Revision added an unwitnessed spelling")
            losses += span in old and span not in new
    mean = sum(correct[w] / n for w, n in types.items()) / len(types)
    print(f"Mean recall over {len(types)} absent spellings {mean:.2%}")
    print(losses, "occurrences lost in revision")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    options = parser.parse_args()
    horse(options.split)
    for name in ("books", "wiki"):
        audit(name, options.split)
