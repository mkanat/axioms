"""Reverse the prompts and choose a title from the entire training corpus."""

from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass, field
from fractions import Fraction
from statistics import median
from typing import TYPE_CHECKING

from ai.training.corpus.encyclopedia import DEST
from ai.training.relations.run import FIELDS, demos, pages, parse, records, show
from ai.training.relations.transfer import Best, align, cells

if TYPE_CHECKING:
    from collections.abc import Iterable

    from ai.training.relations.transfer import Row, Table


@dataclass
class Search:
    """Compare the possible titles for one Mass."""

    table: Table
    pages: int = 0
    best: dict[str, Best] = field(default_factory=dict)

    def observe(self, title: str, row: Row, i: int, count: int) -> None:
        """Evaluate a title using every occurrence of the visible Mass."""
        scores = self.table.compare(cells(row, i, i + 1))
        scores["frequency"] = count
        if not self.best:
            self.best = {name: Best() for name in scores}
        for name, score in scores.items():
            self.best[name].add(title, score)


def retrieve(
    tasks: dict[str, Table], rows: Iterable[tuple[str, str]]
) -> dict[str, Search]:
    """Use only the individual query Mass and demonstration positions."""
    results = {w: Search(table) for w, table in tasks.items()}
    if any(len(w.split()) != 1 for w in results):
        raise ValueError("The inverse test requires single-Mass keys.")
    wanted = set(tasks)
    for title, line in rows:
        row = tuple(line.split())
        hits = wanted.intersection(row)
        if not hits:
            continue
        for mass in hits:
            results[mass].pages += 1
        counts = Counter(w for w in row if w in hits)
        for i, w in enumerate(row):
            if w in hits:
                results[w].observe(title.rstrip("\n"), row, i, counts[w])
    return results


def search(tasks: dict[str, Table]) -> dict[str, Search]:
    """Read the 2023 training leads only."""
    with (
        (DEST / "train.titles").open(encoding="utf-8") as names,
        (DEST / "train.txt").open(encoding="utf-8") as leads,
    ):
        return retrieve(tasks, zip(names, leads, strict=True))


def panel(*, details: bool) -> None:
    """Test element numbers and symbols, each identifying a unique article."""
    examples = pages({t for t, _ in demos("elements", "first")})
    tasks: dict[str, Table] = {}
    for name in FIELDS:
        table = align(examples, demos("elements", name))
        for row in records("elements.answers"):
            key = row[name]
            if key in tasks:
                raise ValueError(f"Ambiguous inverse question {key}")
            tasks[key] = table
    results = search(tasks)
    for name in FIELDS:
        credit: dict[str, Fraction] = {}
        ties: Counter[str] = Counter()
        unique: Counter[str] = Counter()
        exposure = []
        for row in records("elements.answers"):
            key = row[name]
            result = results[key]
            exposure.append(result.pages)
            for method, best in result.best.items():
                winners = best.answers
                ties[method] += len(winners) > 1
                correct = row["title"] in winners
                unique[method] += correct and len(winners) == 1
                score = Fraction(1, len(winners)) if correct else Fraction()
                credit[method] = credit.get(method, Fraction()) + score
                if details and method == "signed":
                    print(
                        key,
                        row["title"],
                        result.pages,
                        sorted(winners)[:3],
                        len(winners),
                    )
        print(
            name,
            "min, median, max pages",
            min(exposure),
            median(exposure),
            max(exposure),
        )
        print("rule   unique exact   ties   credit")
        for method, total in credit.items():
            print(method, unique[method], ties[method], f"{float(total):.4f}")


def main() -> None:
    """Reverse both sides of each example and of the question."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prompt", help="For example 'Cu = Copper|B = Boron|C ='")
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    if args.prompt:
        prompt, key = parse(args.prompt)
        examples = [(title, value) for value, title in prompt]
        table = align(pages({t for t, _ in examples}), examples)
        show(table)
        result = search({key: table})[key]
        print(result.pages, "training pages")
        for method, best in result.best.items():
            print(method, sorted(best.answers)[:5], len(best.answers))
    else:
        panel(details=args.details)


if __name__ == "__main__":
    main()
