"""Complete a seen prefix by combining three positions into an unseen sequence."""

from __future__ import annotations

import argparse
import subprocess
from collections import defaultdict
from dataclasses import dataclass
from typing import TYPE_CHECKING, NamedTuple

from ai.training.alternates.common import ARTICLES, DATA, compile_scan
from ai.training.alternates.heldout import Occurrences, disjoint
from ai.training.alternates.placement.novel import scan, units, variants
from ai.training.alternates.placement.outcomes import rows
from ai.training.alternates.terms import registry

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.alternates.contrast import Pair

RULES = (
    "recipient",
    "partner",
    "both",
    "reverse",
    "swapped",
    "swapped_both",
    "swapped_reverse",
    "loose",
    "loose_both",
    "loose_reverse",
)


class Prefix(NamedTuple):
    """A training prefix and all precomputed alternatives, with zero for no offer."""

    unit: int
    left: int
    available: int
    predictions: tuple[int, ...]


def prefixes() -> Iterator[Prefix]:
    """Read roles in the order used by the text-only writer."""
    with (DATA / "completions").open(encoding="ascii") as f:
        for line in f:
            x, origin, n, *answers = map(int, line.split())
            if len(answers) != len(RULES):
                raise ValueError("Wrong number of offers")
            yield Prefix(x, origin, n, tuple(answers))


class Evidence(NamedTuple):
    """The first continuation and the set of possible answers witnessed later."""

    first: int
    seen: set[int]
    row: int
    start: int


def check(split: str) -> dict[Pair, Evidence]:
    """Inspect held-out occurrences only after generating the complete forecast file."""
    wanted: dict[int, set[int]] = defaultdict(set)
    needed: set[int] = set()
    total = 0
    for q in prefixes():
        wanted[q.unit].add(q.left)
        needed.add(q.left)
        needed.update(q.predictions)
        total += 1
    if sum(len(v) for v in wanted.values()) != total:
        raise ValueError("Repeated prefix")
    with (DATA / "words").open(encoding="utf-8") as f:
        ids = {s.rstrip("\n"): i for i, s in enumerate(f) if i in needed}
    lookup = Occurrences(registry(), wanted)
    actual: dict[Pair, Evidence] = {}
    for _, row, tokens in rows(split):
        for u, i, stop in lookup.locate(tokens):
            if not i or (left := ids.get(tokens[i - 1], 0)) not in wanted[u]:
                continue
            word = ids.get(tokens[stop], 0) if stop < len(tokens) else 0
            actual.setdefault((u, left), Evidence(word, set(), row, i)).seen.add(word)
    print(
        split,
        len(wanted),
        "recipients",
        total,
        "training prefixes",
        len(actual),
        "observed prefixes",
    )
    return actual


@dataclass(slots=True)
class Score:
    """Every distinct observed prefix receives equal weight."""

    n: int = 0
    issued: int = 0
    first: int = 0
    any_use: int = 0

    def add(self, word: int, actual: Evidence) -> None:
        """Score the first occurrence and separately check for any later use."""
        self.n += 1
        if word:
            self.issued += 1
            self.first += word == actual.first
            self.any_use += word in actual.seen


def checks(q: Prefix) -> Iterator[tuple[str, int]]:
    """Keep all refusals. Also compare decisions on common coverage."""
    for i in range(len(RULES)):
        yield "all", i
    if q.available >= 2:
        for i in (0, 1, 2, 3, 5, 8):
            yield "several", i
    offers = q.predictions
    if not offers[2]:
        return
    for i in (0, 1, 2, 3, 5, 8):
        yield "issued", i
    for i in (0, 1, 3, 5, 8):
        if offers[i] and offers[i] != offers[2]:
            name = f"against_{RULES[i]}"
            yield name, 2
            yield name, i


def run(split: str) -> None:
    """Record success and failure on the complete set of eligible prefixes."""
    disjoint(split)
    observed = check(split)
    results: dict[tuple[str, str], Score] = defaultdict(Score)
    with (DATA / f"{split}.contexts").open("w", encoding="ascii") as f:
        for q in prefixes():
            hit = observed.get((q.unit, q.left))
            if hit is None:
                continue
            if hit.first and hit.first in q.predictions:
                print(
                    q.unit,
                    q.left,
                    hit.first,
                    *q.predictions,
                    hit.row,
                    hit.start,
                    file=f,
                )
            for group, i in checks(q):
                results[(group, RULES[i])].add(q.predictions[i], hit)
    print("group method prefixes issued first any")
    for key, s in sorted(results.items()):
        print(*key, s.n, s.issued, s.first, s.any_use)


def verify(split: str) -> None:
    """Recheck every successful first continuation independently of the writer."""
    folder = DATA / f"{split}.audit"
    forms = units(DATA)
    hits = {}
    with (DATA / f"{split}.contexts").open(encoding="ascii") as f:
        for line in f:
            x, left, word, *other = map(int, line.split())
            hits[(x, left, word)] = other[:-2]
    scan(ARTICLES, DATA, folder, ([left, *forms[x], word] for x, left, word in hits))
    seen = variants(list(hits), folder)
    print(len(hits), "first continuations verified", len(seen), "case variants")
    for i, rule in enumerate(RULES):
        correct = [q for q, offers in hits.items() if offers[i] == q[2]]
        print(rule, len(correct), sum(q not in seen for q in correct))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=["train", "dev", "test"])
    stage = parser.parse_args().stage
    if stage == "train":
        subprocess.run(
            [compile_scan("construction/complete"), ARTICLES, DATA], check=True
        )
    else:
        run(stage)
        verify(stage)
