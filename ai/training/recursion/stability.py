"""Check whether re-aligning the origins settles, and how many rows it permits."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from math import comb
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.recursion.run import evaluate, observe, questions, regroup, strongest

if TYPE_CHECKING:
    from ai.training.recursion.run import Groups, Matrix, Rows

type Positions = tuple[frozenset[str], frozenset[str]]


def select(data: Matrix, *, peaks: bool) -> dict[str, Positions]:
    """Keep all observed origins or all initially tied most common ones."""

    def origins(counts: Counter[str]) -> frozenset[str]:
        return strongest(counts, {}) if peaks else frozenset(counts)

    return {
        word: (origins(data.before[word]), origins(data.after[word]))
        for word in data.frequency
        if word.isalpha() and word in data.before and word in data.after
    }


def project(positions: dict[str, Positions], groups: Groups) -> Groups:
    """Identify origins by group without reconsidering which ones to keep."""
    matches: dict[Positions, list[str]] = defaultdict(list)
    for word, (before, after) in positions.items():
        left = frozenset(groups.get(x, x) for x in before)
        right = frozenset(groups.get(x, x) for x in after)
        matches[(left, right)].append(word)
    return {
        word: words[0] for words in matches.values() if len(words) > 1 for word in words
    }


def possible(rows: Rows, groups: Groups) -> int:
    """Count distinct L w R triples allowing every origin substitution."""
    sizes = Counter(groups.values())
    middle: dict[tuple[str, str], set[str]] = defaultdict(set)
    for (left, right), counts in rows.items():
        key = (groups.get(left, left), groups.get(right, right))
        middle[key].update(counts)
    return sum(
        sizes.get(left, 1) * len(words) * sizes.get(right, 1)
        for (left, right), words in middle.items()
    )


def report(data: Matrix, step: int, previous: Groups, current: Groups) -> None:
    """Count pairs of distinct words that remained together across a pass."""
    pairs = sum(comb(n, 2) for n in Counter(current.values()).values())
    overlaps = Counter(
        (previous[w], current[w]) for w in previous.keys() & current.keys()
    )
    kept = sum(comb(n, 2) for n in overlaps.values())
    print(step, len(current), pairs, kept, possible(data.rows, current))


def audit(data: Matrix, rule: str) -> Groups:
    """Compare entire assignments, using the first training Mass as group name."""
    print(rule, "pass grouped pairs retained possible")
    fixed = select(data, peaks=rule == "fixed") if rule != "recount" else {}
    history: list[Groups] = [{}]
    for step in range(1, 65):
        previous = history[-1]
        current = (
            regroup(data, previous) if rule == "recount" else project(fixed, previous)
        )
        if current in history:
            first = history.index(current)
            print("pass", step, "equals", first, "period", step - first)
            return current
        if step <= 4 or step in {16, 64}:
            report(data, step, previous, current)
        history.append(current)
    print("no repeat through 64")
    return history[-1]


def main() -> None:
    """Run the training audit and optionally compare completions on development."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", choices=("brown", "books"))
    parser.add_argument("--dev", action="store_true")
    args = parser.parse_args()
    root = Path("tmp/symbols") / args.corpus
    data = observe(root / "train.txt")
    print("observed", sum(map(len, data.rows.values())))
    complete = audit(data, "all")
    fixed = audit(data, "fixed")
    audit(data, "recount")
    if args.dev:
        cases = questions(root / "dev.tsv")
        second = regroup(data, regroup(data, {}))
        print(
            "pass method cases tried ties offered reached top1 top5 unseen_row_top1 added added_top1"
        )
        methods: dict[str, Groups] = {
            "0": {},
            "all": complete,
            "fixed": fixed,
            "2": second,
        }
        for name, groups in methods.items():
            evaluate(data, cases, groups, name, "")


if __name__ == "__main__":
    main()
