"""Identify which recurring Masses account for first-position changes."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.recurrence.interior.clues.report import trials
from ai.training.recurrence.interior.report import Paired
from ai.training.recurrence.ledger import SOURCE

if TYPE_CHECKING:
    from collections.abc import Iterator


def names(label: str) -> Iterator[str]:
    """Split by alphabetic content, including internally punctuated words."""
    yield "all"
    if label.isalpha():
        yield "letters"
    elif any(x.isalpha() for x in label):
        yield "mixed"
    elif any(x.isnumeric() for x in label):
        yield "number"
    else:
        yield "punctuation"


class Analysis:
    """Count distinct chosen words and the gains associated with each one."""

    def __init__(self) -> None:
        """Retain every first-position change including wrong-to-wrong."""
        self.words: Counter[str] = Counter()
        self.groups: Counter[str] = Counter()
        self.each: dict[str, Paired] = defaultdict(Paired)
        self.totals: dict[str, Paired] = defaultdict(Paired)

    def add(self, word: str, row: int, truth: int, new: int, old: int) -> None:
        """Count involvement before inspecting the reference."""
        self.words[word] += 1
        self.each[word].add(row, 1, (truth,), (new,), (old,))
        for key in names(word):
            self.groups[key] += 1
            self.totals[key].add(row, 1, (truth,), (new,), (old,))

    def show(self, key: str) -> None:
        """Order by the number of decisions followed by first appearance."""
        print("comparison", key, len(self.words), "distinct recurring spellings")
        print("kind spelling changes gains losses positive negative")
        for group in self.groups:
            print("group", group, *self.totals[group].counts()[10:])
        for word, _ in self.words.most_common(10):
            print("word", word, *self.each[word].counts()[10:])


def show(split: str) -> None:
    """Compare direct cue use and use after counting competing first positions."""
    labels = (SOURCE / "index" / "words").read_text(encoding="utf-8").splitlines()
    study = {"tie": Analysis(), "column": Analysis()}
    for t in trials(split, "prefix"):
        if t.h:
            continue
        for prior, trial in (("tie", "cue"), ("column", "column_first")):
            old = t.b.output[prior][0]
            new = t.b.output[trial][0]
            if old != new:
                study[prior].add(labels[new], t.q.row, t.truth[0], new, old)
    for key, v in study.items():
        v.show(key)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    show(parser.parse_args().split)
