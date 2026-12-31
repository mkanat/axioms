"""Suppress or isolate one learned permission for a highlighted occurrence."""

from __future__ import annotations

import argparse
from array import array
from collections import Counter
from dataclasses import dataclass
from typing import TYPE_CHECKING, NamedTuple

from ai.training.editions.discover.bridges import read
from ai.training.editions.discover.common import PRIMARY, source
from ai.training.editions.discover.measure import cards
from ai.training.editions.discover.measure import read as ranks
from ai.training.editions.discover.reading import (
    ROOT,
    TRIALS,
    cases,
    packets,
    score,
    show,
)
from ai.training.editions.discover.trace import Rule, importance

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.editions.discover.common import Words
    from ai.training.editions.discover.measure import Rank
    from ai.training.editions.discover.reading import Item


class RankChange(NamedTuple):
    """New numerator, number strictly ahead and number equal including this row."""

    value: int
    ahead: int
    equal: int

    def unique(self) -> bool:
        """Require an untied first place."""
        return self.ahead == 0 and self.equal == 1


def modify(x: Words, t: Item, rule: Rule, *, add: bool) -> tuple[Words, Rule]:
    """Give just one occurrence a separate identity with the original weight."""
    flag = "."
    if x[t.source] != t.first or flag in x or flag in rule.weights:
        raise ValueError("Unusable occurrence")
    edges = {(flag, t.first)}
    if add:
        edges.add((flag, t.selected))
    else:
        edges.update(rule.links)
        edges.update(
            (flag, b) for a, b in rule.links if a == t.first and b != t.selected
        )
    mass = rule.weights | {flag: rule.weights[t.first]}
    query = (*x[: t.source], flag, *x[t.source + 1 :])
    return query, Rule("changed", edges, mass, rule.unknown)


@dataclass
class Answers:
    """Identical answer lists and weights for every diagnostic."""

    rule: Rule
    offers: list[Words]
    lengths: list[int]

    def compare(
        self, x: Words, t: Item, ref: Rank, *, add: bool, dense: bool
    ) -> RankChange:
        """Re-optimize with one change and compare the result to every answer."""
        query, changed = modify(x, t, self.rule, add=add)
        method = "literal" if add else "gap_either"
        n, key = len(self.offers), ref.answer
        with (ROOT / "test" / "full" / (method + ".bin")).open("rb") as f:
            f.seek(2 * n * ref.query)
            old = array("H", f.read(2 * n))
        gold = changed.compare(query, self.offers[key])
        weight = min(changed.counts((t.first, t.selected)))
        limit = weight if add else 0
        if (old[key], gold.total) != (ref.num, ref.den):
            raise ValueError("Original reference disagrees")
        size = sum(self.rule.counts(x))
        ahead = equal = 0
        for j, (b, previous) in enumerate(zip(self.offers, old, strict=True)):
            den = size + self.lengths[j]
            if not dense and (previous + limit) * gold.total < gold.score * den:
                continue
            if dense or t.selected in b:
                value = changed.compare(query, b).score
                if not limit - weight <= value - previous <= limit:
                    raise ValueError("Score changed by more than one permission")
            else:
                value = previous
            diff = value * gold.total - gold.score * den
            ahead += diff > 0
            equal += diff == 0
        if not equal:
            raise ValueError("Missing reference")
        return RankChange(gold.score, ahead, equal)


def outcomes(
    items: list[Item],
) -> Iterator[tuple[Item, Rank, Rank, RankChange, RankChange]]:
    """Compare with and without the permission in each untouched panel."""
    train = ROOT / "train"
    root = ROOT / "test" / "full"
    refs = cards(PRIMARY, "test", "full")
    question = {r.row: i for i, r in enumerate(refs)}
    main = ranks(root / "gap_either.ranks", refs)
    literal = ranks(root / "literal.ranks", refs)
    prompts, offers = source(root, PRIMARY)
    rule = Rule(
        "gap_either",
        read(train / "gap_either.words"),
        *importance(*source(train, PRIMARY)),
    )
    answers = Answers(rule, offers, [sum(rule.counts(b)) for b in offers])
    seen: set[str] = set()
    for t in items:
        i = question[t.row]
        x = prompts[i]
        drop = answers.compare(x, t, main[i], add=False, dense=False)
        add = answers.compare(x, t, literal[i], add=True, dense=False)
        if t.group not in seen:
            if drop != answers.compare(
                x, t, main[i], add=False, dense=True
            ) or add != answers.compare(x, t, literal[i], add=True, dense=True):
                raise ValueError("Ranks differ after the complete scan")
            seen.add(t.group)
        yield t, main[i], literal[i], drop, add


def run(*, rated: bool) -> None:
    """Keep the original packet selection and show paired changes by panel."""
    items = cases("test")
    grouped = packets(items)
    votes = (
        score(grouped, show("test", grouped, ROOT / "test" / "readings"))
        if rated
        else {}
    )
    totals: Counter[tuple[str, str, str]] = Counter()
    path = ROOT / "test" / "readings" / "diagnostic.tsv"
    with path.open("w", encoding="ascii") as f:
        print(
            "group row votes prior after drop_ahead drop_equal literal plus plus_ahead plus_equal".replace(
                " ", "\t"
            ),
            file=f,
        )
        for t, main, literal, drop, add in outcomes(items):
            label = votes.get((t, 0), "-")
            print(
                t.group,
                t.row,
                label,
                main.num,
                *drop,
                literal.num,
                *add,
                sep="\t",
                file=f,
            )
            for part in ("all", "MM"):
                if part == "MM" and label != part:
                    continue
                totals[(t.group, part, "n")] += 1
                totals[(t.group, part, "reduced")] += drop.value < main.num
                totals[(t.group, part, "lost")] += not drop.unique()
                totals[(t.group, part, "gained")] += add.unique() and not literal.top()
                totals[(t.group, part, "both")] += (
                    not drop.unique() and add.unique() and not literal.top()
                )
    names = ("n", "reduced", "lost", "gained", "both")
    print("group part", *names)
    for group in TRIALS:
        for part in ("all", "MM") if rated else ("all",):
            print(group, part, *(totals[(group, part, k)] for k in names))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--score", action="store_true")
    run(rated=parser.parse_args().score)
