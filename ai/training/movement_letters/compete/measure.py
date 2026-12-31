"""Compare every altered interval and all its boundaries with the held-out words."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict

from ai.training.movement_letters.boundaries import Division, compare
from ai.training.movement_letters.compete.reconsider import MODES, WORK, Context
from ai.training.movement_letters.cuts import units
from ai.training.movement_letters.motions import signs


def measure(split: str) -> None:
    """Reconstruct the old division once and charge every change in each mode."""
    context = Context.load()
    totals: dict[str, Counter[str]] = defaultdict(Counter)
    scores: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    for row, goal, sign in zip(
        units(split), units(split, given=True), signs(split), strict=True
    ):
        if not goal or not sign:
            continue
        item = context.origin(row, sign)
        original = item.row if item else context.nested.apply(row)
        if "".join(goal) != "".join(original):
            raise ValueError("Input letters changed")
        old = Division.of(original)
        exact = Division.of(goal)
        kind = item.kind if item else "outside"
        count = totals[kind]
        count["rows"] += 1
        count["gold"] += len(exact.words)
        count["guess"] += len(old.words)
        count["hits"] += len(exact.words & old.words)
        count["initial"] += old == exact
        if not item:
            continue
        for mode in MODES:
            result = context.revise(item, mode)
            if result:
                if "".join(result.row) != "".join(original):
                    raise ValueError("Changed letters")
                tally = scores[(kind, mode)]
                compare(tally, exact, old, Division.of(result.row))
                tally["changed_h"] += bool(result.head and result.head != item.head)
    save(split, totals, scores)


def save(
    split: str,
    totals: dict[str, Counter[str]],
    scores: dict[tuple[str, str], Counter[str]],
) -> None:
    """Keep denominators and both gains and losses for every row type."""
    measures = [
        "changed",
        "added",
        "add_hits",
        "removed",
        "remove_hits",
        "gained",
        "lost",
        "right",
        "changed_h",
    ]
    with (WORK / f"{split}-boundaries.tsv").open("w", encoding="ascii") as out:
        print(
            "group",
            "mode",
            "rows",
            "gold",
            "guessed",
            "correct",
            "exact",
            "f1",
            *measures,
            sep="\t",
            file=out,
        )
        for k in (*sorted(totals), "all"):
            base = totals[k] if k != "all" else total(list(totals.values()))
            for mode in MODES:
                diff = (
                    scores.get((k, mode), Counter())
                    if k != "all"
                    else total([c for (_, m), c in scores.items() if m == mode])
                )
                hits = base["hits"] + diff["right"]
                guessed = base["guess"] + diff["words"]
                exact = base["initial"] + diff["gained"] - diff["lost"]
                print(
                    k,
                    mode,
                    base["rows"],
                    base["gold"],
                    guessed,
                    hits,
                    exact,
                    f"{200 * hits / (guessed + base['gold']):.4f}",
                    *(diff[stat] for stat in measures),
                    sep="\t",
                    file=out,
                )


def total(parts: list[Counter[str]]) -> Counter[str]:
    """Retain any negative differences while pooling groups."""
    result: Counter[str] = Counter()
    for part in parts:
        result.update(part)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    measure(parser.parse_args().split)
