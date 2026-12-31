"""Exchange one- and two-word Collections aligned by two outside origins."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from itertools import pairwise
from math import perm, prod
from multiprocessing import get_context
from pathlib import Path
from typing import TYPE_CHECKING

from .columns import Roles
from .data import END, PANELS, SOURCE, START, WORK, Text, divide, lines, windows
from .joins import Top
from .score import RESULTS, save

if TYPE_CHECKING:
    from collections.abc import Iterator

    from .data import Edge, Line, Rows
    from .score import Values

type Exchanges = dict[Edge, Counter[Line]]
type Candidates = dict[int, dict[str, Top]]
LIMIT = 1000


class Intervals:
    """Keep units sharing a frame and every other observed use of each."""

    def __init__(self, text: Text) -> None:
        """Retain every different exterior once for each aligned pair of units."""
        self.text = text
        self.frames: dict[Edge, set[Line]] = defaultdict(set)
        self.left: dict[Line, set[str]] = defaultdict(set)
        self.right: dict[Line, set[str]] = defaultdict(set)
        self.both: dict[Line, set[Edge]] = defaultdict(set)
        for row in text.rows:
            for k in (3, 4):
                for r in windows((START, *row, END), k):
                    outside, u, v = r[0], r[1:-1], r[-1]
                    if outside != START or v != END:
                        self.frames[(outside, v)].add(u)
                    if outside != START:
                        self.left[u].add(outside)
                    if v != END:
                        self.right[u].add(v)
                    if outside != START and v != END:
                        self.both[u].add((outside, v))

    def links(self, width: int) -> Exchanges:
        """Count distinct exterior frames relating a specific pair to a different unit."""
        links: Exchanges = defaultdict(Counter)
        for units in self.frames.values():
            if len(units) < 2:
                continue
            for unit in units:
                if len(unit) == 2:
                    links[(unit[0], unit[1])].update(
                        x for x in units if len(x) == width and x != unit
                    )
        return links

    def extend(self, pair: Edge, others: Counter[Line]) -> Iterator[tuple[Line, int]]:
        """Count a triple only if exactly its transferred contact is new."""
        a, b = pair
        before: Counter[str] = Counter()
        after: Counter[str] = Counter()
        surround: Counter[Edge] = Counter()
        for x, n in others.items():
            for c in self.left[x]:
                before[c] += n
            for d in self.right[x]:
                after[d] += n
            for s in self.both[x]:
                surround[s] += n
        for c, n in before.items():
            if (c, a) not in self.text.pairs:
                yield (c, a, b), n
        for d, n in after.items():
            if (b, d) not in self.text.pairs:
                yield (a, b, d), n
        for (c, d), n in surround.items():
            if self.text.triples.isdisjoint(((c, a, b), (a, b, d))):
                yield (c, a, b, d), n

    def propose(self, width: int, roles: Roles) -> tuple[Candidates, Counter[int]]:
        """Compare support, component frequency and the direction of the boundary votes."""
        output = {
            k: {m: Top(LIMIT) for m in ("support", "frequency", "vote")} for k in (3, 4)
        }
        totals: Counter[int] = Counter()
        scale = 2 * self.text.words.total() + 1
        for pair, others in self.links(width).items():
            if not others:
                continue
            for seq, n in self.extend(pair, others):
                k = len(seq)
                table = output[k]
                totals[k] += 1
                name = " ".join(seq)
                frequency = self.text.pairs[pair]
                if k == 4 or seq[-2:] == pair:
                    frequency *= self.text.words[seq[0]]
                if k == 4 or seq[:2] == pair:
                    frequency *= self.text.words[seq[-1]]
                table["support"].add(n, name)
                table["frequency"].add(frequency, name)
                # At most one vote per frame and donor, never more than all distinct intervals.
                vote = sum(
                    roles.one.vote(x, y) + roles.two.vote(x, y)
                    for x, y in pairwise(seq)
                )
                table["vote"].add((vote + 2 * (k - 1)) * scale + n, name)
        return output, totals


def opportunities(row: Line, item: Line, *, fixed: bool) -> float:
    """Calculate expected occurrences of one span in the permutations of a multiset."""
    n = len(row)
    k = len(item)
    if k > n:
        return 0.0
    inside = row[1:-1] if fixed else row
    counts = Counter(inside)

    def assignments(part: Line) -> int:
        return prod(perm(counts[x], m) for x, m in Counter(part).items())

    if fixed and k == n:
        return (
            int(row[0] == item[0] and row[-1] == item[-1])
            * assignments(item[1:-1])
            / perm(k - 2, k - 2)
        )
    count = assignments(item)
    if fixed and row[0] == item[0]:
        count += assignments(item[1:])
    if fixed and row[-1] == item[-1]:
        count += assignments(item[:-1])
    return count / perm(len(inside), k - 1)


class TestSet:
    """Only the scoring code receives test rows."""

    def __init__(self, training: Rows, held: Rows, k: int) -> None:
        """Index occurrences for the exact rearrangement controls."""
        old = {s for r in training for s in windows(r, k)}
        self.targets = Counter(s for r in held for s in windows(r, k) if s not in old)
        self.rows: dict[str, set[int]] = defaultdict(set)
        self.held = held
        for i, r in enumerate(held):
            for w in r:
                self.rows[w].add(i)

    def score(self, items: list[Line]) -> Values:
        """Compare exact matches with held rows containing the same words."""
        hits = [x for x in items if x in self.targets]
        shuffled = fixed = 0.0
        for x in items:
            for i in sorted(set.intersection(*(self.rows[w] for w in x))):
                shuffled += opportunities(self.held[i], x, fixed=False)
                fixed += opportunities(self.held[i], x, fixed=True)
        return (
            len(items),
            len(self.targets),
            len(hits),
            sum(self.targets[h] for h in hits),
            f"{shuffled:.8f}",
            f"{fixed:.8f}",
        )


def evaluate(job: tuple[Path, Path, str]) -> list[Values]:
    """Restrict the number of emitted texts in exactly the same way for each rule."""
    source, work, panel = job
    train, held = divide(source, panel)
    text = Text(lines(train))
    inventory = Intervals(text)
    roles = Roles(text.rows)
    result: list[Values] = []
    raw: list[Values] = []
    for width in (1, 2):
        outputs, totals = inventory.propose(width, roles)
        for k, table in outputs.items():
            test = TestSet(text.rows, lines(held), k)
            for method, top in table.items():
                ranked = [s for _, s in top.ranked()]
                raw.extend((width, k, method, i, s) for i, s in enumerate(ranked, 1))
                for budget in (100, LIMIT):
                    score = test.score([tuple(s.split()) for s in ranked[:budget]])
                    result.append((panel, width, k, method, budget, totals[k], *score))
    save(work / f"interval-{panel}.tsv", "width length method rank form", raw)
    return result


def main() -> None:
    """Run the exchanges in each training partition."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=SOURCE)
    parser.add_argument("--out", type=Path, default=RESULTS)
    parser.add_argument("--work", type=Path, default=WORK)
    parser.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args()
    args.work.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(
        max_workers=args.jobs, mp_context=get_context("spawn")
    ) as pool:
        groups = list(pool.map(evaluate, [(args.source, args.work, p) for p in PANELS]))
    save(
        args.out / "interval.tsv",
        "panel width length method budget available offers targets hits occurrences shuffled fixed",
        (r for g in groups for r in g),
    )


if __name__ == "__main__":
    main()
