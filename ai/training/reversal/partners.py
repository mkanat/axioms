"""Test whether the relative number of partners identifies acceptable edits."""

from __future__ import annotations

from collections import Counter
from itertools import product
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.reversal.discover import SPLITS, read, rows
from ai.training.reversal.panel import blind, digest, grade, pool, sample
from ai.training.reversal.run import sources

if TYPE_CHECKING:
    from ai.training.reversal.panel import Sentence
    from ai.training.reversal.run import Shift, Words

JUDGMENTS = Path(__file__).with_suffix(".tsv")
LIMIT = 40


def partner_counts() -> tuple[Counter[str], Counter[str]]:
    """Count distinct partners for each X in each of the two positions."""
    rule, common = read()
    observed = {
        s
        for row in rows(SPLITS[0])
        for s, _, exact in sources(row, rule, common)
        if exact
    }
    return Counter(s.x for s in observed if s.forward), Counter(
        s.x for s in observed if not s.forward
    )


def match(
    available: dict[Shift, Sentence], supported: set[Shift]
) -> list[tuple[Shift, Shift]]:
    """Hold Y fixed, restrict count bands and avoid reusing the first panel's X or Y."""
    first = sample(available)
    used_x = {s.x for s in first}
    used_y = {s.y for s in first}
    count, opposite = partner_counts()
    groups: dict[tuple[Words, int, bool], tuple[list[Shift], list[Shift]]] = {}
    after: dict[Shift, str] = {}
    for s, (row, at) in available.items():
        if s.x in used_x or s.y in used_y:
            continue
        a, b = count[s.x], opposite[s.x]
        if not a or not b or a == b:
            continue
        after[s] = row[at + 3 + len(s.y)]
        key = (s.y, (a + b).bit_length(), after[s].isalpha())
        groups.setdefault(key, ([], []))[int(a > b)].append(s)
    possible = [
        (u, v)
        for left, right in groups.values()
        for u, v in product(left, right)
        if available[u][0] != available[v][0]
    ]

    def rank(pair: tuple[Shift, Shift]) -> tuple[bool, bool, str]:
        u, v = pair
        return (
            u not in supported,
            after[u] != after[v],
            digest(" ".join((u.x, v.x, *u.y))),
        )

    chosen: list[tuple[Shift, Shift]] = []
    for u, v in sorted(possible, key=rank):
        if u.y in used_y or u.x in used_x or v.x in used_x:
            continue
        chosen.append((u, v))
        used_x.update((u.x, v.x))
        used_y.add(u.y)
        if len(chosen) >= LIMIT:
            break
    print("Possible", len(possible), "chosen", len(chosen))
    print(
        "Both roles and same next",
        Counter((u in supported, after[u] == after[v]) for u, v in chosen),
    )
    return chosen


def main() -> None:
    """Blind the alternatives and compare paired outcomes."""
    rule, available, supported = pool()
    pairs = match(available, supported)
    labels = blind(
        rule,
        (
            (s, available[s], direction, {"partners": s.alternatives(rule)[0]})
            for pair in pairs
            for s, direction in zip(pair, ("more", "fewer"), strict=True)
        ),
        "partners.tsv",
    )
    if JUDGMENTS.exists():
        accepted = grade(labels, JUDGMENTS)
        ids = list(labels)
        print(
            "Preserved, more vs fewer",
            Counter(
                (u in accepted, v in accepted)
                for u, v in zip(ids[::2], ids[1::2], strict=True)
            ),
        )


if __name__ == "__main__":
    main()
