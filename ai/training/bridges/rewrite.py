"""Test the three new occupants on the same real donor sentence from B."""

from __future__ import annotations

import argparse
from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.bridges.propose import offers
from ai.training.bridges.readings import Display, gather, make
from ai.training.bridges.sets import read
from ai.training.bridges.tables import PG, Books
from ai.training.completion.evaluate import key
from ai.training.completion.index import Index

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.bridges.propose import Offer
    from ai.training.bridges.sets import Words


class Sentence(NamedTuple):
    """The source on display and which of its words might change."""

    cell: Offer
    start: int
    words: list[str]

    def changes(self, group: Words) -> Iterator[Display]:
        """Let all three recipients try taking the same position."""
        i = self.cell.donor
        j = self.cell.first - self.start
        for k, w in enumerate(group.words):
            if i == k:
                continue
            edit = self.words.copy()
            edit[j] = w
            yield Display(self.cell.group, (i, k), " ".join(self.words), " ".join(edit))


def sentence(t: Index, g: Words, trial: Offer) -> Sentence | None:
    """Use a short span delimited by observed punctuation or a paragraph start."""
    pos = trial.first
    start, stop = t.starts[t.row(pos) : t.row(pos) + 2]
    marks = {t.ids[x] for x in ".!?"}
    a = b = pos
    while a > start and t.text[a - 1] not in marks and pos - a <= 25:
        a -= 1
    while b < stop - 1 and t.text[b] not in marks and b - a <= 25:
        b += 1
    if b >= stop - 1 or t.text[b] not in marks or b - a > 25:
        return None
    words = [t.words[x] for x in t.text[a : b + 1]]
    if words[pos - a] != g.words[trial.donor] or words[pos + 1 - a] != trial.word:
        raise ValueError("Invalid transfer")
    if not 5 <= sum(w[0].isalpha() for w in words) <= 22:
        return None
    if any(w != "," and not w[0].isalpha() for w in words[:-1]):
        return None
    if sum(words.count(x) for x in g.words) != 1:
        return None
    return Sentence(trial, a, words)


def sample() -> list[Sentence]:
    """Retain one positive-direction display per group, without any pairing score."""
    t = Index(PG / "index")
    books = Books.find(t)
    groups = read()
    candidates = [x for x in offers("main") if x.sign == 1]
    candidates.sort(key=lambda x: (x.rank, key(f"{x.first}/context")))
    selected: dict[int, Sentence] = {}
    for case in candidates:
        if case.first >= books.starts[books.cut]:
            raise ValueError("Not a source in B")
        if case.group in selected:
            continue
        item = sentence(t, groups[case.group], case)
        if item is not None:
            selected[case.group] = item
    return [selected[i] for i in sorted(selected)]


def readings(rows: list[Sentence]) -> list[Display]:
    """Create three distinct displays for each usable group."""
    groups = read()
    return [d for s in rows for d in s.changes(groups[s.cell.group])]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gather", action="store_true")
    rows = sample()
    print(len(rows), Counter(x.cell.rank for x in rows))
    if parser.parse_args().gather:
        gather(readings(rows), "books", 8)
    else:
        make(readings(rows), "books", 8)
