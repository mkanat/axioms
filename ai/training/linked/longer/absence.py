"""Check for direct evidence outside the frame limits for two-step proposals."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.linked.longer.collect import MAX_WIDTH
from ai.training.linked.longer.evaluate import read
from ai.training.linked.longer.index import FORMS
from ai.training.linked.questions import utterances
from ai.training.rephrase.exchanges import sentences

if TYPE_CHECKING:
    from ai.training.linked.questions import Words

type Change = tuple[tuple[str, ...], tuple[str, ...]]


def present(requested: set[Change], rows: set[Words]) -> set[Change]:
    """Test every literal substitution in any row, even short and crowded frames."""
    wanted: dict[Words, set[Words]] = defaultdict(set)
    for x, y in requested:
        wanted[x].add(y)
    initials = {x[0] for x in wanted}
    found: set[Change] = set()
    for row in rows:
        for start, w in enumerate(row):
            if w not in initials:
                continue
            for stop in range(start + 1, min(len(row), start + MAX_WIDTH) + 1):
                x = row[start:stop]
                if x not in wanted:
                    continue
                for y in tuple(wanted[x]):
                    if row[:start] + y + row[stop:] in rows:
                        found.add((x, y))
                        wanted[x].remove(y)
                if not wanted[x]:
                    del wanted[x]
    return found


def check(part: str) -> None:
    """Give the denominator as well as successes for the stricter omission."""
    rows = utterances(part)
    tests = [t for t, _ in read(part, rows)]
    names = ("common_new", "mix_new")
    needed = {
        i for t in tests for k, r in t.chosen.items() if k in names for i in (r.x, r.y)
    }
    vocabulary = {}
    with FORMS.open(encoding="utf-8") as data:
        for i, line in enumerate(data):
            if i in needed:
                s, n = line.split("\t")
                vocabulary[i] = (int(n), tuple(s.split()))

    def pair(x: int, y: int) -> Change:
        left, right = sorted((vocabulary[x], vocabulary[y]))
        return left[1], right[1]

    edits = {pair(r.x, r.y) for t in tests for k, r in t.chosen.items() if k in names}
    found = present(edits, set(sentences()))
    totals: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    for t in tests:
        for name in names:
            if name not in t.chosen:
                continue
            w = t.chosen[name]
            stats = totals[(t.ids.panel, name)]
            stats["offered"] += 1
            if pair(w.x, w.y) in found:
                continue
            hit = t.guesses[name] in t.answers
            stats["absent"] += 1
            stats["hits"] += hit
            stats["new"] += bool(t.required())
            stats["new_hits"] += hit and bool(t.required())
            if hit and name == "common_new":
                print(t.ids.panel, t.ids.source, *t.ids.targets)
    for key, v in sorted(totals.items()):
        print(*key, dict(v))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=["dev", "test"])
    check(parser.parse_args().part)
