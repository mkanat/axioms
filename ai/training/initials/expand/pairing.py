"""Offer two real next positions for the same short Mass with different readings."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from itertools import combinations, product
from typing import TYPE_CHECKING, NamedTuple

from ai.training.initials.expand.catalog import COLLECTIONS, names
from ai.training.initials.expand.context import INITIALS, examples
from ai.training.initials.expand.continuation import Inherited
from ai.training.initials.expand.score import key, trials

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.initials.expand.context import Example
    from ai.training.initials.expand.continuation import Totals
    from ai.training.initials.expand.score import Trial

READINGS = ("label", "align", "rotate")


class Pair(NamedTuple):
    """Use every chosen pair even if its long name was unseen in training."""

    a: Trial
    b: Trial

    def compare(self, group: Totals, method: str, threshold: int) -> int:
        """Count support for the two placements, then swap them."""
        x, y = self.a.case.answer, self.b.case.answer
        u, v = (
            group[t.form() if method == "label" else t.guess.choices[method]]
            for t in self
        )
        original = int(u[x] >= threshold) + int(v[y] >= threshold)
        crossed = int(u[y] >= threshold) + int(v[x] >= threshold)
        return int(original > crossed) - int(original < crossed)


def pairs(cases: Iterable[Trial]) -> Iterator[Pair]:
    """Choose at most one pair per spelling per test setting."""
    groups: dict[tuple[str, str], list[Trial]] = defaultdict(list)
    for t in cases:
        if t.case.kind in {"contract", "later"} and t.marked():
            groups[(t.case.kind, t.case.prompt.short)].append(t)
    for group in groups.values():
        for a, b in combinations(sorted(group, key=lambda t: key(t.case)), 2):
            if a.form() != b.form() and a.case.answer != b.case.answer:
                yield Pair(a, b)
                break


def support(letter: str, tests: list[Pair]) -> dict[str, dict[str, Totals]]:
    """Measure both directions on the same earlier articles."""
    needed = {p.a.case.prompt.short for p in tests}
    recorded: dict[str, list[Example]] = defaultdict(list)
    for r in examples("train", letter):
        if r.kind == "repeat" and r.prompt.short in needed:
            recorded[r.prompt.short].append(r)
    result: dict[str, dict[str, Totals]] = {}
    for short in needed:
        seen = Inherited(recorded[short], [])
        result[short] = {
            "repeat": seen.by_name,
            "previous": seen.before,
            "mixed": seen.rotated,
            "full": defaultdict(Counter),
            "back": defaultdict(Counter),
        }
    catalog = names()
    with (COLLECTIONS / (letter + ".tsv")).open(encoding="utf-8") as f:
        for line in f:
            i, _, _, _, left, right = line.rstrip("\n").split("\t")
            short, spelling = catalog[int(i)]
            if short in needed:
                group = result[short]
                group["full"][spelling][right.casefold()] += 1
                group["back"][spelling][left.rpartition(" ")[2].casefold()] += 1
    return result


def report(split: str) -> None:
    """Separate known labels, inferred labels and deliberately misassigned labels."""
    selected = list(pairs(trials(split, Counter(), supply=False)))
    totals: dict[tuple[str, str, int, str], Counter[int]] = defaultdict(Counter)
    for letter in INITIALS:
        tests = [p for p in selected if p.a.case.prompt.short[0] == letter]
        if not tests:
            continue
        rows = support(letter, tests)
        for pair in tests:
            label = pair.a.case.kind
            alpha = all(t.case.answer.isalpha() for t in pair)
            for source, votes in rows[pair.a.case.prompt.short].items():
                for n, reading in product((1, 2), READINGS):
                    k = (label, source, n, reading)
                    score = pair.compare(votes, reading, n)
                    totals[k][score] += 1
                    if alpha:
                        k = (label + "-letters", source, n, reading)
                        totals[k][score] += 1
    print("kind origin minimum reading n more tie fewer")
    for k, s in sorted(totals.items()):
        print(*k, s.total(), s[1], s[0], s[-1])


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("split", choices=("dev", "test"))
    report(cli.parse_args().split)
