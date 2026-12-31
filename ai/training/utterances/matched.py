"""Match English book and Tatoeba training rows by length and terminal mark."""

from __future__ import annotations

import argparse
from collections import Counter
from heapq import heappush, heapreplace
from typing import TYPE_CHECKING

from ai.training.completion.index import Index, build
from ai.training.corpus.prepare import number
from ai.training.utterances.changes import write
from ai.training.utterances.measure import prepare
from ai.training.utterances.observe import DATA, MARKS, MAX_WORDS, OUT, observe
from ai.training.utterances.prose import PG, segments

if TYPE_CHECKING:
    from pathlib import Path

WORK = OUT / "matched"
UTTERANCES = WORK / "tatoeba"
BOOKS = WORK / "pg19"
type Bin = tuple[int, str]


class Sample:
    """Keep the requested number of distinct rows with smallest stable ranks."""

    def __init__(self, count: int) -> None:
        """Rank is a function of the row, independent of how often it appears."""
        self.count = count
        self.heap: list[tuple[int, str]] = []
        self.rows: set[str] = set()

    def add(self, text: str) -> None:
        """Discard rows whose rank cannot qualify on a later appearance."""
        if text in self.rows or not self.count:
            return
        pair = -number("sample " + text), text
        if len(self.rows) < self.count:
            heappush(self.heap, pair)
        elif pair > self.heap[0]:
            _, dropped = heapreplace(self.heap, pair)
            self.rows.remove(dropped)
        else:
            return
        self.rows.add(text)


def utterances() -> dict[Bin, set[str]]:
    """Keep exactly the folded, simple rows used to observe linked changes."""
    rows: dict[Bin, set[str]] = {
        (n, mark): set() for n in range(4, MAX_WORDS + 1) for mark in MARKS
    }
    with (DATA / "train.txt").open(encoding="utf-8") as train:
        for line in train:
            words = line.casefold().split()
            if (
                5 <= len(words) <= MAX_WORDS + 1
                and words[-1] in MARKS
                and all(w[0].isalnum() for w in words[:-1])
            ):
                rows[(len(words) - 1, words[-1])].add(" ".join(words))
    return rows


def save(folder: Path, rows: list[str]) -> None:
    """Give both corpora an order unrelated to sampling or corpus position."""
    rows.sort(key=lambda t: (number("order " + t), t))
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / "train.txt").open("w", encoding="utf-8") as target:
        for text in rows:
            print(text, file=target)
    print(folder, len(rows), "rows written", flush=True)


def sample() -> None:
    """Draw matching samples from all paragraphs in the PG-19 train split."""
    subsets = {key: Sample(len(rows)) for key, rows in utterances().items()}
    counts: Counter[Bin] = Counter()
    with (PG / "train.txt").open(encoding="utf-8") as train:
        for n, line in enumerate(train, 1):
            for _, body in segments(line, 3):
                if len(body) <= MAX_WORDS + 1:
                    key = len(body) - 1, body[-1]
                    subsets[key].add(" ".join(body))
                    counts[key] += 1
            if n % 2_000_000 == 0:
                print(
                    n,
                    "paragraphs",
                    counts.total(),
                    "eligible",
                    sum(len(s.rows) for s in subsets.values()),
                    "retained",
                    flush=True,
                )
    print("words mark Tatoeba PG-occurrences each", flush=True)
    for key, s in subsets.items():
        print(*key, s.count, counts[key], len(s.rows), flush=True)
    save(BOOKS, [row for s in subsets.values() for row in s.rows])
    limits = {key: len(s.rows) for key, s in subsets.items()}
    del subsets
    chosen = []
    for key, rows in utterances().items():
        take = Sample(limits[key])
        for text in rows:
            take.add(text)
        chosen.extend(take.rows)
    save(UTTERANCES, chosen)


def observe_sample(folder: Path) -> None:
    """Build the same two-position evidence and a separate overlap index."""
    build(folder / "train.txt", folder / "index")
    book = Index(folder / "index")
    observe(book, folder / "pairs")
    write(book, "after", folder)
    prepare(folder, folder)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=("sample", "train"))
    args = parser.parse_args()
    if args.task == "sample":
        sample()
    else:
        for path in (BOOKS, UTTERANCES):
            observe_sample(path)
