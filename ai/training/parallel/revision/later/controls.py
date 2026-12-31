"""Test whether the direction of neighboring positions explains the choices."""

from __future__ import annotations

import argparse
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT, Index
from ai.training.parallel.revision.blocks import examples, project, rank
from ai.training.parallel.revision.choose import overlap
from ai.training.parallel.revision.later.run import scenarios
from ai.training.parallel.revision.panel import Trial
from ai.training.parallel.revision.regroup import report
from ai.training.parallel.revision.signals import locate, shared

if TYPE_CHECKING:
    from ai.training.parallel.revision.panel import Case

type Events = Counter[tuple[int, int]]


class Archive:
    """Recount every position, including those of frequent words."""

    def __init__(self, source: str) -> None:
        """Keep one corpus and populate only requested words."""
        self.index = Index(ROOT / source / "index")
        self.table = lru_cache(maxsize=128)(self._table)

    def _table(self, word: str) -> Events:
        x = self.index.ids.get(word, -1)
        result: Events = Counter()
        t = self.index.text
        for p in self.index.witnesses([x], 1):
            result[(-1, t[p - 1])] += 1
            result[(1, t[p + 1])] += 1
        if result.total() != 2 * self.index.frequency(x):
            raise ValueError("Uncounted occurrence")
        return result

    def links(self, x: str, z: str, visible: set[int]) -> dict[str, Fraction]:
        """Test how much of each frequency-controlled comparison survives."""
        u, v = self.table(x), self.table(z)
        f, g = u.total(), v.total()
        return {
            "all": shared(u, v),
            "similar_frequency": Fraction(min(f, g), max(f, g, 1)),
            "high_frequency": Fraction(f),
            "length": Fraction(min(len(x), len(z)), max(len(x), len(z))),
            "letters": overlap(x, z),
            "unordered": shared(pool(u), pool(v)),
            "reverse": shared(invert(u), v),
            "unprompted": shared(remove(u, visible), remove(v, visible)),
            "boundary": shared(boundaries(self.index, u), boundaries(self.index, v)),
            "sets": shared(Counter(u.keys()), Counter(v.keys())),
        }


def pool(items: Events) -> Events:
    """Keep the neighboring Mass but remove which side it was on."""
    new: Events = Counter()
    for (_, w), n in items.items():
        new[(0, w)] += n
    return new


def invert(items: Events) -> Events:
    """Reflect one Mass's observed positions."""
    return Counter({(-d, w): n for (d, w), n in items.items()})


def remove(items: Events, visible: set[int]) -> Events:
    """Discard every neighbor that is also visible anywhere in the prompt."""
    return Counter({(d, w): n for (d, w), n in items.items() if w not in visible})


def boundaries(index: Index, items: Events) -> Events:
    """Retain punctuation, other marks and paragraph boundaries only."""
    return Counter(
        {(d, w): n for (d, w), n in items.items() if not index.words[w].isalpha()}
    )


def assess(q: Case, archive: Archive) -> Trial:
    """Reconstruct the same two offerings for the post-hoc controls."""
    rows = examples(q.text)
    if len(rows) != 2 or rank(rows[0])["whole"] != rank(rows[1])["whole"]:
        raise ValueError("Expected two original sources")
    x, y = rows
    alternatives = [project(r, separate=False) for r in rows]
    cells = locate(x, y)
    if len(cells) != 1:
        raise ValueError("Check the candidate count")
    (s,) = cells
    words = set(
        archive.index.encode(
            tuple(
                word
                for ex in rows
                for line in (*ex.past, *ex.current, ex.visible, ex.ending, ex.prefix)
                for word in line
            )
        )
    )
    left = archive.links(s.first, s.new, words)
    right = archive.links(s.second, s.new, words)
    decisions = {}
    for key, first in left.items():
        second = right[key]
        if s.new == s.first or (s.new != s.second and first > second):
            choice = alternatives[:1]
        elif s.new == s.second or first < second:
            choice = alternatives[1:]
        else:
            choice = alternatives
        decisions[key] = choice
    print(
        q.name,
        s,
        round(float(left["all"]), 6),
        round(float(right["all"]), 6),
        int(decisions["all"] == [q.answer]),
    )
    return Trial(decisions, q.answer, q.answer in alternatives)


def audit(source: str) -> None:
    """Compare the full set, distinct vocabulary sets and a disjoint subset."""
    lib = Archive(source)
    all_trials = []
    different = []
    disjoint = []
    seen: set[frozenset[str]] = set()
    used: set[str] = set()
    for scenario in scenarios():
        a, b = scenario.pair(new=True)
        pair = assess(a, lib), assess(b, lib)
        all_trials.append(pair)
        key = frozenset(scenario.labels)
        if key not in seen:
            different.append(pair)
            seen.add(key)
        if not used & key:
            disjoint.append(pair)
            used.update(key)
    report("all", all_trials)
    report("distinct", different)
    report("disjoint", disjoint)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus", default="pg19", choices=("tatoeba", "pg19"))
    audit(parser.parse_args().corpus)
