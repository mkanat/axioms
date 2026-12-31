"""Use an observed change of spelling to pick between two external placements."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from itertools import combinations, product
from multiprocessing import get_context
from pathlib import Path
from typing import TYPE_CHECKING

from .columns import part, sign
from .data import END, PANELS, SOURCE, START, divide, lines
from .score import RESULTS, save

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from .data import Edge, Records, Rows
    from .score import Values

type Variants = dict[Edge, list[Edge]]
type Observations = dict[str, Counter[str]]
type PairCounts = Counter[Edge]
type Cases = dict[tuple[Edge, Edge, str], PairCounts]
type Group = dict[tuple[str, str], Totals]


def changes(words: Iterable[str], side: int) -> Variants:
    """Align by the longest common host of at least two letters.

    Positive side changes a suffix, negative side a prefix. Empty
    alternatives participate. Reject ambiguous and extended sign codes.
    """
    by_host: dict[str, set[str]] = defaultdict(set)
    for word in words:
        if word.isalpha() and word.islower():
            for k in range(min(3, len(word) - 1)):
                i = len(word) - k if side == 1 else k
                if side == 1:
                    by_host[word[:i]].add(word[i:])
                else:
                    by_host[word[i:]].add(word[:i])
    result: Variants = defaultdict(list)
    for host in sorted(by_host):
        for a, b in combinations(sorted(by_host[host]), 2):
            if a and a[0 if side == 1 else -1] == b[0 if side == 1 else -1]:
                continue
            result[(a, b)].append(
                (host + a, host + b) if side == 1 else (a + host, b + host)
            )
    return result


def outside(side: int, row: tuple[str, ...], i: int) -> str:
    """Read the inward-facing sign of an adjacent word or the line endpoint."""
    if i + side < 0:
        return START
    if i + side >= len(row):
        return END
    return part(row[i + side], side)


def cases(held: Records, side: int, look: int) -> Cases:
    """Make assignments from two disjoint placements within each held-out folio."""
    sites: dict[str, dict[str, list[tuple[str, int, str]]]] = defaultdict(
        lambda: defaultdict[(str, list[tuple[str, int, str]])](list)
    )
    for r in held:
        for i, w in enumerate(r.line):
            sites[r.folio][w].append((r.name, i, outside(look, r.line, i)))
    trials: Cases = {}
    for folio, local in sites.items():
        for change, forms in changes(local, side).items():
            for x, y in forms:
                contrasts = Counter(
                    (u, v)
                    for (r, i, u), (s, j, v) in product(local[x], local[y])
                    if u != v and (r != s or abs(i - j) > 1)
                )
                if contrasts:
                    trials[(change, (x, y), folio)] = contrasts
    return trials


def margins(a: Counter[str], b: Counter[str]) -> Counter[str]:
    """Subtract proportions by cross multiplication."""
    m, n = a.total(), b.total()
    return Counter({k: n * a[k] - m * b[k] for k in a.keys() | b.keys()})


def votes(profile: Observations, examples: list[Edge]) -> Counter[str]:
    """One vote per host and neighbor. No weight for host abundance."""
    total: Counter[str] = Counter()
    for x, y in examples:
        total.update({f: sign(v) for f, v in margins(profile[x], profile[y]).items()})
    return total


class Evidence:
    """Demonstrations from other words with the same recurring change."""

    def __init__(self, rows: Rows, side: int, look: int) -> None:
        """Count immediate surroundings, including Start and End."""
        self.profile: Observations = defaultdict(Counter)
        self.edge: Observations = defaultdict(Counter)
        self.look = look
        for row in rows:
            for i, w in enumerate(row):
                f = outside(look, row, i)
                self.profile[w][f] += 1
                self.edge[part(w, -look)][f] += 1
        self.examples = changes(self.profile, side)

    def examples_for(self, change: Edge, forms: Edge) -> list[Edge]:
        """Remove both tested forms as demonstration words, even under another host."""
        return [
            (a, b)
            for a, b in self.examples.get(change, ())
            if a not in forms and b not in forms
        ]

    def rules(self, examples: list[Edge], forms: Edge) -> dict[str, Counter[str]]:
        """Compare matched changes, re-pairings, pooled counts and the exposed sign."""
        first, second = zip(*examples, strict=True)
        half = len(examples) // 2
        shifted = list(zip(first, (*second[half:], *second[:half]), strict=True))
        left: Counter[str] = Counter()
        right: Counter[str] = Counter()
        for a, b in examples:
            left.update(self.profile[a])
            right.update(self.profile[b])
        x, y = forms
        a = part(x, -self.look)
        b = part(y, -self.look)
        exposed = (
            Counter()
            if a == b
            else margins(
                self.edge[a] - self.profile.get(x, Counter()),
                self.edge[b] - self.profile.get(y, Counter()),
            )
        )
        return {
            "change": votes(self.profile, examples),
            "rotate": votes(self.profile, shifted),
            "pooled": margins(left, right),
            "edge": exposed,
        }


@dataclass
class Totals:
    """Keep assignment counts and the direction for each host on each folio."""

    wins: int = 0
    losses: int = 0
    ties: int = 0
    positive: int = 0
    negative: int = 0
    equal: int = 0

    def update(self, score: Counter[str], contrasts: PairCounts) -> None:
        """Count outcomes separately before giving the unit one vote."""
        outcomes: Counter[int] = Counter()
        for (u, v), n in contrasts.items():
            outcomes[sign(score[u] - score[v])] += n
        self.wins += outcomes[1]
        self.losses += outcomes[-1]
        self.ties += outcomes[0]
        self.positive += int(outcomes[1] > outcomes[-1])
        self.negative += int(outcomes[1] < outcomes[-1])
        self.equal += int(outcomes[1] == outcomes[-1])

    def fields(self) -> Values:
        """Tabular output."""
        return (
            self.wins,
            self.losses,
            self.ties,
            self.positive,
            self.negative,
            self.equal,
        )


def groups(
    evidence: Evidence, change: Edge, forms: Edge, observed: PairCounts
) -> Iterator[tuple[str, PairCounts]]:
    """Keep a full set and preselected restrictions."""
    yield "all", observed
    x, y = forms
    if x not in evidence.profile or y not in evidence.profile:
        yield "absent", observed
    if part(x, -evidence.look) == part(y, -evidence.look):
        yield "same-edge", observed
        if part(x, -2 * evidence.look) == part(y, -2 * evidence.look):
            yield "same-two", observed
    internal = Counter(
        {
            (u, v): n
            for (u, v), n in observed.items()
            if u not in {START, END} and v not in {START, END}
        }
    )
    if internal:
        yield "interior", internal
    if change == ("", "y"):
        yield "add-y", observed
        if internal:
            q = Counter({(u, v): n for (u, v), n in internal.items() if "q" in {u, v}})
            if q:
                yield "add-y-q", q


def exercise(train: Rows, held: Records, side: int, look: int) -> list[Values]:
    """Keep the same assignments for each competing source of evidence."""
    evidence = Evidence(train, side, look)
    stats: Group = defaultdict(Totals)
    for (change, forms, _), contrasts in cases(held, side, look).items():
        examples = evidence.examples_for(change, forms)
        if len(examples) < 3:
            stats[("unsupported", "none")].update(Counter(), contrasts)
            continue
        rules = evidence.rules(examples, forms)
        for name, opportunities in groups(evidence, change, forms, contrasts):
            for method, score in rules.items():
                stats[(name, method)].update(score, opportunities)
        label = "->".join(s or "_" for s in change)
        stats[(label, "change")].update(rules["change"], contrasts)
        stats[(label, "edge")].update(rules["edge"], contrasts)
    return [
        (
            "suffix" if side == 1 else "prefix",
            "right" if look == 1 else "left",
            name,
            method,
            *t.fields(),
        )
        for (name, method), t in sorted(stats.items())
    ]


def evaluate(job: tuple[Path, str]) -> list[Values]:
    """Evaluate both directions, with an additional opposite-side control."""
    source, panel = job
    train, held = divide(source, panel)
    rows = lines(train)
    return [
        (panel, *r)
        for side in (1, -1)
        for look in (1, -1)
        for r in exercise(rows, held, side, look)
    ]


def main() -> None:
    """Compare different spellings of a common host across folios."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=SOURCE)
    parser.add_argument("--out", type=Path, default=RESULTS)
    parser.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args()
    with ProcessPoolExecutor(
        max_workers=args.jobs, mp_context=get_context("spawn")
    ) as pool:
        detail = [
            r
            for group in pool.map(evaluate, [(args.source, p) for p in PANELS])
            for r in group
        ]
    header = "panel side neighbor change method wins losses ties hosts_for hosts_against hosts_tied"
    save(args.out / "edits.tsv", header, (r for r in detail if "->" not in str(r[3])))
    save(
        args.out / "changes.tsv",
        header,
        (r for r in detail if "->" in str(r[3]) and str(r[0]).startswith("s")),
    )


if __name__ == "__main__":
    main()
