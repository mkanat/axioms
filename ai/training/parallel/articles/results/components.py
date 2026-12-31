"""Post hoc paired checks on the stored forecasts for the original paragraph."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from ai.training.parallel.articles.answers import Screening
from ai.training.parallel.articles.evaluate import Pair, units
from ai.training.parallel.articles.forecast import folded
from ai.training.parallel.articles.tables import DEST

if TYPE_CHECKING:
    from ai.training.parallel.articles.evaluate import Unit

PAIRS = (
    ("columns", "reuse"),
    ("split", "reuse"),
    ("split", "direct"),
    ("split", "agreement"),
    ("agreement", "reuse"),
    ("together", "split"),
    ("origin_two", "two"),
)


@dataclass
class Comparison:
    """Retain page-level differences for every paired contrast."""

    pages: Counter[str] = field(default_factory=Counter)
    results: dict[tuple[str, str], Pair] = field(
        default_factory=lambda: defaultdict(Pair)
    )

    def record(self, case: Unit) -> None:
        """Measure six positions through End after all proposals were made."""
        name = case.record.prompt.page
        goal = folded(case.record.response())
        self.pages[name] += 1
        for a, b in PAIRS:
            self.results[(a, b)].record(name, goal, case.short[a], case.short[b])


def score(split: str) -> None:
    """Compare changing components within an interval against the fixed alternatives."""
    screen = Screening.read(split)
    rows: set[int] = set()
    totals: dict[str, Comparison] = defaultdict(Comparison)
    for case in units(split):
        row = case.panel.row
        first = row not in rows
        rows.add(row)
        if not case.retained(screen):
            continue
        totals["screened"].record(case)
        novel = screen.novelty(case.record)[0]
        totals["novel" if novel else "other"].record(case)
        if novel:
            if first:
                totals["novel_first"].record(case)
            for label in case.structure():
                if label in {"lower5", "lower12"}:
                    totals[f"novel_{label}"].record(case)
    DEST.mkdir(exist_ok=True, parents=True)
    with (DEST / f"{split}.components.tsv").open("w", encoding="utf-8") as f:
        base = totals["screened"]
        columns = tuple(base.results[PAIRS[0]].summary(base.pages))
        print(
            "group",
            "requests",
            "pages",
            "method",
            "control",
            *columns,
            sep="\t",
            file=f,
        )
        for name, group in totals.items():
            for (a, b), pair in group.results.items():
                result = pair.summary(group.pages)
                print(
                    name,
                    group.pages.total(),
                    len(group.pages),
                    a,
                    b,
                    *(result[k] for k in columns),
                    sep="\t",
                    file=f,
                )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", choices=["dev", "test"], default="dev")
    score(parser.parse_args().split)
