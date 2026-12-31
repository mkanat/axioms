"""Check long names, insertions and repetition effects after prediction."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from statistics import fmean
from typing import TYPE_CHECKING

from ai.training.name_endings.forms import LOWER, OUT, form
from ai.training.name_endings.report import read_results

if TYPE_CHECKING:
    from ai.training.name_endings.report import Case

METHODS = ("modal", "joint", "without_gaps", "licensed", "column", "binary")


def balanced(rows: list[Case], method: str, *, include_tail: bool) -> float:
    """Weight distinct first Masses or distinct names equally."""
    successes: Counter[tuple[str, ...]] = Counter()
    totals: Counter[tuple[str, ...]] = Counter()
    for row in rows:
        key = (row.head, *row.tail) if include_tail else (row.head,)
        successes[key] += row.choices[method] == row.tail
        totals[key] += 1
    return fmean(successes[k] / n for k, n in totals.items())


def summary(rows: list[Case]) -> None:
    """Show both the net change and how many hits moved both ways."""
    basic = "modal"
    for method in METHODS:
        old = [q.choices[basic] == q.tail for q in rows]
        new = [q.choices[method] == q.tail for q in rows]
        print(
            method,
            sum(new),
            sum(not a and b for a, b in zip(old, new, strict=True)),
            sum(a and not b for a, b in zip(old, new, strict=True)),
            round(100 * balanced(rows, method, include_tail=False), 2),
            round(100 * balanced(rows, method, include_tail=True), 2),
        )


def main() -> None:
    """Count every eligible introduction, preserving original case for gaps."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("--limit", type=int, default=2048)
    args = parser.parse_args()
    trials = read_results(OUT, args.split, args.limit)
    panels: dict[str, list[Case]] = defaultdict(list)
    with (OUT / f"{args.split}.keys").open(encoding="utf-8") as names:
        for line, trial in zip(names, trials, strict=True):
            if trial.kind == "mention":
                words = line.split("\t")[3].split()
                panels[str(len(words))].append(trial)
                if len(words) > 1:
                    lower = any(form(w) == LOWER for w in words)
                    panels["interior" if lower else "capitals"].append(trial)
                    panels["long"].append(trial)
    print("panel n distinct", *METHODS, "top_title top_count top_hits")
    for panel, rows in sorted(panels.items()):
        titles = Counter((r.head, *r.tail) for r in rows)
        name, count = titles.most_common(1)[0]
        hits = sum(
            (r.head, *r.tail) == name and r.choices["joint"] == r.tail for r in rows
        )
        print(
            panel,
            len(rows),
            len(titles),
            *(sum(r.choices[m] == r.tail for r in rows) for m in METHODS),
            " ".join(name),
            count,
            hits,
        )
    print("method exact gained lost equal_head_percent equal_name_percent")
    summary(panels["long"])


if __name__ == "__main__":
    main()
