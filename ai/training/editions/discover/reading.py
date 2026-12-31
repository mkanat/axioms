"""Test what the highlighted alignments mean, with each alternative read separately."""

from __future__ import annotations

import argparse
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.editions.lookup import rows
from ai.training.corpus.prepare import number
from ai.training.editions.discover.bridges import read
from ai.training.editions.discover.common import HERE, OUT, PRIMARY, pair, source
from ai.training.editions.discover.measure import cards
from ai.training.editions.discover.measure import read as ranks
from ai.training.editions.discover.multiple import distant, support
from ai.training.editions.discover.trace import Rule, importance

if TYPE_CHECKING:
    from collections.abc import Iterator
    from fractions import Fraction
    from pathlib import Path

    from ai.training.editions.discover.common import Pair, Words
    from ai.training.editions.discover.trace import Match

ROOT = OUT / PRIMARY
TRIALS = ("competing", "recovered")
CAP = 64


class Item(NamedTuple):
    """One focus and two proposed counterparts. These indices count projected words."""

    group: str
    row: int
    source: int
    chosen: int
    other: int
    first: str
    selected: str
    alternate: str
    weaker: bool

    def kind(self) -> tuple[str, str, str]:
        """Limit repeats of the same three words, even when the choices reverse."""
        return (
            self.first,
            min(self.selected, self.alternate),
            max(self.selected, self.alternate),
        )


@dataclass
class Alignment:
    """A pair of passages and the ordered alignment supplied by the writer."""

    row: int
    left: Words
    right: Words
    match: Match
    rule: Rule

    def force(self, i: int, j: int) -> int:
        """Force the indicated occurrence pair, leaving the two remainders free."""
        return (
            self.rule.compare(self.left[:i], self.right[:j]).score
            + min(self.rule.counts((self.left[i], self.right[j])))
            + self.rule.compare(self.left[i + 1 :], self.right[j + 1 :]).score
        )

    def questions(self, group: str, counts: dict[Pair, Fraction]) -> Iterator[Item]:
        """Compare two equal contributions at different positions."""
        for i, j in self.match.path:
            x, y = self.left[i], self.right[j]
            if x in self.right or y in self.left or not distant(x, y):
                continue
            for k, z in enumerate(self.right):
                if z == y or z in self.left or not distant(x, z):
                    continue
                if min(self.rule.counts((x, y))) != min(self.rule.counts((x, z))):
                    continue
                if group == "competing":
                    if (x, z) not in self.rule.links or self.force(
                        i, k
                    ) >= self.match.score:
                        continue
                    weaker = counts[(x, y)] <= counts[(x, z)]
                else:
                    if (x, z) in self.rule.links:
                        continue
                    if not any(
                        v == k and self.left[u] not in self.right
                        for u, v in self.match.path
                    ):
                        continue
                    weaker = False
                yield Item(group, self.row, i, j, k, x, y, z, weaker)


def sample(offers: dict[str, dict[int, list[Item]]]) -> list[Item]:
    """Select one passage per address and limit the influence of any one word."""
    result: list[Item] = []
    used: set[int] = set()
    for name in TRIALS:
        n = 0
        freq: Counter[str] = Counter()
        forms: Counter[tuple[str, str, str]] = Counter()
        for row in sorted(offers[name], key=lambda r: number(f"row 0 {name} {r}")):
            if row in used:
                continue
            items = sorted(offers[name][row], key=lambda t: number(f"item 0 {t}"))
            for t in items:
                if forms[t.kind()] >= 2 or freq[t.first] >= 8:
                    continue
                result.append(t)
                used.add(row)
                forms[t.kind()] += 1
                freq[t.first] += 1
                n += 1
                break
            if n >= CAP:
                break
    return result


def cases(split: str) -> list[Item]:
    """Keep only clean passages with a unique correct answer from Gap."""
    train = ROOT / "train"
    place = ROOT / split / "full"
    refs = cards(PRIMARY, split, "full")
    a, b = source(place, PRIMARY)
    gap = ranks(place / "gap_either.ranks", refs)
    literal = ranks(place / "literal.ranks", refs)
    rule = Rule(
        "gap_either",
        read(train / "gap_either.words"),
        *importance(*source(train, PRIMARY)),
    )
    counts = support(train / "first.counts", 6)
    pool: dict[str, dict[int, list[Item]]] = {g: defaultdict(list) for g in TRIALS}
    for i, v in enumerate(refs):
        if gap[i].top() != 1 or not v.clear:
            continue
        x, y = a[i], b[v.right]
        match = rule.compare(x, y)
        if (match.score, match.total) != (gap[i].num, gap[i].den):
            raise ValueError("Incorrect reconstruction")
        example = Alignment(v.row, x, y, match, rule)
        for group in TRIALS:
            if group == "recovered" and literal[i].top() > 0:
                continue
            for t in example.questions(group, counts):
                pool[group][v.row].append(t)
    return sample(pool)


class Show(NamedTuple):
    """A display has one highlighted word per passage and no alternative answer."""

    item: Item
    side: int
    reading: int


def packets(items: list[Item]) -> dict[str, list[Show]]:
    """No two readings of one passage share a packet."""
    result: dict[str, list[Show]] = defaultdict(list)
    for reading in range(2):
        order = sorted(items, key=lambda t: number(f"order 0 {reading} {t.row}"))
        for i, t in enumerate(order):
            bit = number(f"version 0 {reading} {t.row}") % 2
            for side in range(2):
                key = f"{reading} {i // 32} {bit ^ side}"
                token = f"{number(key):064x}"[:12]
                result[token].append(Show(t, side, reading))
    for name, p in result.items():
        if len({s.item.row for s in p}) != len(p):
            raise ValueError("Repeated address visible")
        p.sort(key=lambda s, n=name: number(f"shown 0 {n} {s.item.row}"))
    return result


def mark(words: Words, k: int, expected: str) -> str:
    """Restore the source spelling and punctuation around each marked word."""
    actual = [i for i, w in enumerate(words) if w.casefold().isalpha()][k]
    if words[actual].casefold() != expected:
        raise ValueError("Spelling at the selected position changed")
    return " ".join(f"[[{w}]]" if i == actual else w for i, w in enumerate(words))


def show(split: str, grouped: dict[str, list[Show]], place: Path) -> dict[str, str]:
    """Emit displays in blind order with a digest for each packet."""
    left, right = pair(PRIMARY)
    data = list(rows(split, (left, right)))
    hashes = {}
    for name, p in grouped.items():
        pages = []
        for j, s in enumerate(p, 1):
            t = s.item
            excerpt = data[t.row].text
            a = mark(excerpt[left], t.source, t.first)
            b = mark(
                excerpt[right],
                t.other if s.side else t.chosen,
                t.alternate if s.side else t.selected,
            )
            pages.append(f"{j}. {a}\n   {b}\n")
        blob = "\n".join(pages).encode()
        (place / (name + ".txt")).write_bytes(blob)
        hashes[name] = hashlib.sha256(blob).hexdigest()
    return hashes


def score(
    packs: dict[str, list[Show]], digests: dict[str, str]
) -> dict[tuple[Item, int], str]:
    """Require two judgments of every occurrence and a complete packet record."""
    labels: dict[tuple[Item, int], list[str]] = defaultdict(list)
    with (HERE / "ratings.tsv").open(encoding="ascii") as f:
        for line in f:
            name, stamp, votes = line.split()
            if (
                stamp != digests.pop(name)
                or len(votes) != len(packs[name])
                or set(votes) - set("MPDNU")
            ):
                raise ValueError("Incomplete or misidentified packet")
            for choice, s in zip(votes, packs[name], strict=True):
                labels[(s.item, s.side)].append(choice)
    if digests or any(len(c) != 2 for c in labels.values()):
        raise ValueError("Missing judgment")
    return {k: "".join(sorted(v)) for k, v in labels.items()}


def report(items: list[Item], votes: dict[tuple[Item, int], str]) -> None:
    """Show all accepted pairs and paired changes with disagreements retained."""
    for group in TRIALS:
        sample = [t for t in items if t.group == group]
        for x in (0, 1):
            print(group, x, sorted(Counter(votes[(t, x)] for t in sample).items()))
        for part in (sample, [t for t in sample if t.weaker]):
            if not part:
                continue
            for agree in ("M", "MP"):
                ab = [
                    tuple(set(votes[(t, x)]) <= set(agree) for x in (0, 1))
                    for t in part
                ]
                print(
                    group,
                    len(part),
                    agree,
                    *(
                        ab.count(status)
                        for status in (
                            (True, False),
                            (False, True),
                            (True, True),
                            (False, False),
                        )
                    ),
                )


def run(split: str, *, measure: bool) -> None:
    """Write the blind packets or replay their ratings."""
    place = ROOT / split / "readings"
    place.mkdir(parents=True, exist_ok=True)
    items = cases(split)
    grouped = packets(items)
    digests = show(split, grouped, place)
    print("panels", Counter(t.group for t in items))
    print("weaker", sum(t.weaker for t in items))
    if measure:
        if split != "test":
            raise ValueError("Ratings are for the test only")
        report(items, score(grouped, digests))
    else:
        for name in sorted(grouped):
            print(name, digests[name], len(grouped[name]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--score", action="store_true")
    args = parser.parse_args()
    run(args.split, measure=args.score)
