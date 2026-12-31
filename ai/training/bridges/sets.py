"""Make three complete pairings compete for the same four observed positions."""

from __future__ import annotations

import argparse
from collections import Counter
from fractions import Fraction
from itertools import combinations
from typing import TYPE_CHECKING, NamedTuple

from ai.training.bridges.frames import OUT, TATOEBA, canonical, frames
from ai.training.completion.evaluate import key
from ai.training.completion.index import ROOT, Index

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

type Four = tuple[str, str, str, str]
type Pair = tuple[str, str]
type Link = tuple[int, int]
type Matching = tuple[Link, Link]
ORDERS: tuple[Matching, ...] = (
    ((0, 1), (2, 3)),
    ((0, 2), (1, 3)),
    ((0, 3), (1, 2)),
)
EDGES: tuple[Link, ...] = tuple(edge for choice in ORDERS for edge in choice)
STUDY = ("main", "mixed")


class Words(NamedTuple):
    """A quartet from a single frame and two corroborating pairs."""

    words: Four
    cut: int
    row: int
    winner: int
    share: Fraction

    def pairs(self, side: int) -> tuple[Pair, Pair]:
        """Return the two pairs under any assignment."""
        (a, b), (c, d) = ORDERS[side]
        return (self.words[a], self.words[b]), (self.words[c], self.words[d])

    def signature(self) -> str:
        """Give this set a reproducible name."""
        return key(" ".join(self.words))


class Evidence(NamedTuple):
    """Whole utterances alone supply the primary evidence."""

    freq: dict[str, int]
    eligible: set[str]
    narrow: Counter[Pair]


def inventory() -> Evidence:
    """Use raw frequencies and capitalization only to bound the vocabulary."""
    a = Index(TATOEBA / "index")
    b = Index(ROOT / "pg100m" / "index")
    freq = {x: a.frequency(i) for x, i in a.ids.items()}
    capitals: Counter[str] = Counter()
    count: Counter[str] = Counter()
    with (TATOEBA / "train.txt").open(encoding="utf-8") as f:
        for line in f:
            for v in line.split()[1:]:
                word = v.casefold()
                count[word] += 1
                capitals[word] += v[0].isupper()
    valid = {
        x
        for x in canonical(a.words)
        if freq[x] >= 20
        and 2 * capitals[x] < count[x]
        and b.frequency(b.ids.get(x, -1)) >= 50
    }
    narrow: Counter[Pair] = Counter()
    for _, _, words in frames():
        if len(words) == 2:
            narrow[(words[0], words[1])] += 1
    return Evidence(freq, valid, narrow)


def possible(eligible: set[str]) -> dict[Four, tuple[int, int]]:
    """Record one shared frame for every eligible four-word set."""
    cases: dict[Four, tuple[int, int]] = {}
    for j, i, forms in frames():
        if not 4 <= len(forms) <= 12:
            continue
        items = [t for t in forms if t in eligible]
        for a, b, c, d in combinations(items, 4):
            cases.setdefault((a, b, c, d), (j, i))
    return cases


def cover(count: int, total: int) -> Fraction:
    """Measure shared narrow uses relative to total appearances."""
    return Fraction(count, total - count)


def choose(w: Four, evidence: Evidence) -> tuple[int, Fraction]:
    """Compare the weaker link in each of the three pairings."""
    rates = []
    for side, order in enumerate(ORDERS):
        rates.append(
            (
                min(
                    cover(
                        evidence.narrow[(w[i], w[j])],
                        evidence.freq[w[i]] + evidence.freq[w[j]],
                    )
                    for i, j in order
                ),
                side,
            )
        )
    rates.sort(reverse=True)
    if rates[0][0] == rates[1][0]:
        return -1, Fraction()
    return rates[0][1], rates[0][0]


def separate(ranked: Sequence[Words]) -> Iterator[Words]:
    """Never let a Mass appear in two quartets within a panel."""
    busy: set[str] = set()
    for item in ranked:
        if busy.isdisjoint(item.words):
            busy.update(item.words)
            yield item


def write(panel: str, selected: list[Words]) -> None:
    """Save the groups and origins before using later books."""
    with (OUT / f"{panel}.tsv").open("w", encoding="utf-8") as f:
        for item in selected:
            w, j, i, best, c = item
            f.write("\t".join((*w, str(j), str(i), str(best), str(c))) + "\n")
    total = len(selected)
    print(
        panel,
        total,
        "named",
        sum(s.winner >= 0 for s in selected),
        len({x for s in selected for x in s.words}),
    )


def read(panel: str = "main") -> list[Words]:
    """Read the frozen data for one grouping."""
    rows = []
    with (OUT / f"{panel}.tsv").open(encoding="utf-8") as f:
        for line in f:
            x, y, z, t, j, i, w, c = line.split()
            rows.append(Words((x, y, z, t), int(j), int(i), int(w), Fraction(c)))
    return rows


def make() -> None:
    """Select main and less selective groups using A and B word counts."""
    e = inventory()
    with (OUT / "narrow.tsv").open("w", encoding="utf-8") as f:
        for (x, y), n in sorted(e.narrow.items()):
            f.write(f"{x}\t{y}\t{n}\n")
    all_sets = possible(e.eligible)
    keep = []
    for w, (j, i) in all_sets.items():
        winner, share = choose(w, e)
        if winner != -1:
            keep.append(Words(w, j, i, winner, share))
    print(
        len(e.eligible), "eligible Masses", len(all_sets), "sets", len(keep), "decisive"
    )
    keep.sort(key=lambda r: (-r.share, r.words))
    write("main", list(separate(keep)))
    shuffled = [Words(w, j, i, -1, Fraction()) for w, (j, i) in all_sets.items()]
    shuffled.sort(key=Words.signature)
    mixed = []
    for r in separate(shuffled):
        winner, share = choose(r.words, e)
        mixed.append(r._replace(winner=winner, share=share))
    write("mixed", mixed)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", action="store_true")
    if parser.parse_args().build:
        make()
    for panel in STUDY:
        print(panel, Counter(w.winner for w in read(panel)))
