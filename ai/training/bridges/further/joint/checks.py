"""Condition on the changed origins and compare consistent alternate assignments."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from statistics import median
from typing import TYPE_CHECKING

from ai.training.bridges.compare import partner
from ai.training.bridges.further.joint.align import MAINS
from ai.training.bridges.further.joint.propose import preference
from ai.training.bridges.further.joint.results import panels
from ai.training.bridges.sets import read
from ai.training.completion.evaluate import key

if TYPE_CHECKING:
    from ai.training.bridges.further.joint.align import Triple
    from ai.training.bridges.further.joint.results import Result, Results

type Pattern = tuple[tuple[int, int, int], ...]


def pattern(t: Triple) -> Pattern:
    """Encode the assignments favoring each candidate only where they differ."""
    return tuple(
        (
            e.group,
            next(k for k in range(3) if partner(k, e.anchor) == e.selected),
            next(k for k in range(3) if partner(k, e.anchor) == e.other),
        )
        for e in t.origins
        if e.differs()
    )


def choose(p: Pattern, order: list[int]) -> int:
    """Choose by number of supporting exchanges after changing earlier links."""
    support = sum(int(order[h] == y) - int(order[h] == z) for h, y, z in p)
    return preference(support, 0)


def shuffle(rows: list[Result], rules: list[list[int]]) -> str:
    """Reuse each group choice everywhere that group contributes."""
    effects: Counter[Pattern] = Counter()
    for r in rows:
        effects[pattern(r.trial.case)] += r.margin()
    nonzero = [(p, n) for p, n in effects.items() if n]
    differences = [sum(n * choose(p, rule) for p, n in nonzero) for rule in rules]
    target = effects.total()
    return f"actual={target} low={min(differences)} median={median(differences)} high={max(differences)} reached={sum(d >= target for d in differences)}"


def close(r: Result) -> bool:
    """Require nonzero exposures within a factor of 1.25 in B and D separately."""
    _, y, z, _, a, b = r.trial.exposure
    return (
        min(a, b) > 0
        and 4 * max(y, z) <= 5 * min(y, z)
        and 4 * max(a, b) <= 5 * min(a, b)
    )


def without(r: Result, omit: set[int]) -> bool:
    """Omit a comparison only when an excluded origin distinguishes the words."""
    return not any(e.group in omit and e.differs() for e in r.trial.case.origins)


def summary(rows: list[Result]) -> str:
    """Keep counts by triple and offer distinct."""
    counts = [
        len(rows),
        sum(r.count > 0 for r in rows),
        sum(r.count for r in rows),
        sum(r.first for r in rows),
        sum(r.second for r in rows),
    ]
    return "/".join(map(str, counts))


def specific(name: str, data: Results) -> None:
    """Trace the effect of frequent earlier decisions down to signed exchanges."""
    numbered: dict[int, list[int]] = defaultdict(list)
    exact: dict[tuple[int, ...], list[int]] = defaultdict(list)
    for i, r in enumerate(data["following"]):
        for e in r.trial.case.origins:
            if e.differs():
                numbered[e.group].append(i)
                exact[e[:5]].append(i)
    roots = read()
    for facet, groups in (("group", numbered), ("exchange", exact)):
        for k, indices in sorted(groups.items(), key=lambda x: (-len(x[1]), x[0]))[:10]:
            root = roots[k] if isinstance(k, int) else roots[k[0]]
            description = (
                root.words
                if isinstance(k, int)
                else tuple(root.words[i] for i in k[2:])
            )
            metrics = {
                label: summary([rows[i] for i in indices])
                for label, rows in data.items()
                if label in {"following", "preceding", "SC", "Y"}
            }
            print(name, facet, k, description, metrics)


def check(name: str, data: Results, orders: list[list[int]]) -> None:
    """Compare the prespecified screens and inspect disagreement with direct counts."""
    specific(name, data)
    for label, rows in data.items():
        if label not in {
            "following",
            "preceding",
            "reverse_following",
            "reverse_preceding",
            "SC",
            "Y",
        }:
            continue
        print(name, label, "shuffle", shuffle(rows, orders))
        print(
            name,
            label,
            "without",
            summary([r for r in rows if without(r, {163, 386})]),
            "close",
            summary([r for r in rows if close(r)]),
        )
        if label == "following":
            for method in ("common_b", "common_d", "neighbors_b", "neighbors_d"):
                print(
                    name,
                    label,
                    method,
                    *(
                        summary([r for r in rows if r.trial.votes[method] == i])
                        for i in (1, -1, 0)
                    ),
                )
            print(
                name,
                "three and one",
                summary(
                    [
                        r
                        for r in rows
                        if len(r.trial.case.origins) == 3
                        and len(pattern(r.trial.case)) == 1
                    ]
                ),
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--positions-only", action="store_true")
    args = parser.parse_args()
    n = len(read())
    draws = [
        [int(key(f"joint/{seed}/{i}"), 16) % 3 for i in range(n)]
        for seed in range(1000)
    ]
    for panel, scores in panels(readings=not args.positions_only):
        if panel in MAINS:
            check(panel, scores, draws)
