"""Retest the same position questions with joint training pages withheld."""

from __future__ import annotations

import argparse
import subprocess
from collections import defaultdict
from itertools import combinations
from typing import TYPE_CHECKING

from ai.training.alternates.common import DATA, compile_scan
from ai.training.alternates.contrast import load, pairs
from ai.training.alternates.judge import Outcome, differences, surface
from ai.training.alternates.references import confirmed, mentions
from ai.training.alternates.shared import direct, masks
from ai.training.alternates.terms import registry, strict

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.alternates.contrast import Choice, Pair


type SetKey = tuple[int, ...]
METHODS = tuple(
    f"{arm}_{source}_{rule}"
    for arm in ("original", "apart")
    for source in ("restricted", "pairs", "single")
    for rule in ("aligned", "loose", "mirror")
)


def identity(item: Choice) -> SetKey:
    """Discard every role, direction and target before matching."""
    return tuple(sorted(u for u in item if u >= 0))


def collect(split: str) -> None:
    """Use precisely 32 of the 64 frozen observations per spelling in both arms."""
    together = direct(split)
    sets = sorted({identity(c) for c in load(split)})
    source = DATA / f"{split}.sets"
    retained = 0
    with source.open("w", encoding="ascii") as out:
        for group in sets:
            skip = masks(group, together)
            if any(m.bit_count() > 32 for m in skip.values()):
                continue
            print(len(group), *(x for p in skip.items() for x in p), file=out)
            retained += 1
    print(split, len(sets), "unordered sets", retained, "with enough observations")
    subprocess.run(
        [
            compile_scan("isolation/inspect"),
            DATA,
            source,
            DATA / f"{split}.isolated",
            "32",
        ],
        check=True,
    )


def answers(path: Path) -> dict[SetKey, dict[Pair, tuple[int, ...]]]:
    """Align the reported scores for every unordered pair in a question."""
    result: dict[SetKey, dict[Pair, tuple[int, ...]]] = {}
    m = len(METHODS) // 2
    with path.open(encoding="ascii") as f:
        for line in f:
            n, *row = map(int, line.split())
            key = tuple(row[:n])
            paired = list(combinations(key, 2))
            if key in result or len(row) != n + 2 * m * len(paired):
                raise ValueError("Invalid result width")
            block = len(paired) * m
            result[key] = {}
            for i, p in enumerate(paired):
                start = n + i * m
                values = tuple(
                    row[start : start + m] + row[start + block : start + block + m]
                )
                result[key][p] = values
    return result


def run(split: str) -> None:
    """Report the original and re-counted arms over exactly the same tasks."""
    table = answers(DATA / f"{split}.isolated")
    forms = registry()
    labels = confirmed(split)
    previous = {r.target for r in mentions("dev")} if split == "test" else set()
    results: dict[tuple[str, str, str], Outcome] = defaultdict(Outcome)
    for item in load(split):
        evidence = table.get(identity(item))
        if evidence is None:
            continue
        delta = differences([evidence[p] for p in pairs(item)])
        a, b = labels[item.positive].target, labels[item.negative].target
        key = (a, -1) if item.second < 0 else (min(a, b), max(a, b))
        kind = "one" if item.second < 0 else "two"
        groups = ["all"]
        if all(strict(forms[u], forms[v]) for u, v in pairs(item)):
            groups.append("strict")
            groups.extend(surface(item, forms))
            if previous and a not in previous and b not in previous:
                groups.append("new_targets")
        for name in groups:
            for method, d in zip(METHODS, delta, strict=True):
                results[(kind, name, method)].add(key, d)
    print("origins group method total wins ties losses targets raw balanced")
    for row, score in sorted(results.items()):
        print(*row, *score.report())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    s = parser.parse_args().split
    collect(s)
    run(s)
