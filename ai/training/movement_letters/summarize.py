"""Combine all scores and put the oversampled test groups back in proportion."""

from __future__ import annotations

import csv
from collections import Counter, defaultdict

from ai.training.corpus.tatoeba import DEST
from ai.training.movement_letters.cuts import Rule, units
from ai.training.movement_letters.motions import WORK
from ai.training.movement_letters.panels import PANELS
from ai.training.movement_letters.sample import CUTS, KEY, condition, outside, sample


def population() -> Counter[str]:
    """Check the blind sample against the full eligible population once more."""
    candidates = outside()
    rules = {name: Rule.load(name) for name in CUTS}
    groups = sample()
    size: Counter[str] = Counter()
    with (DEST / "test.ids").open(encoding="ascii") as ids:
        for line, units_before in zip(ids, units("test"), strict=True):
            uid = line.strip()
            if uid in candidates:
                label = condition(units_before, rules)
                if uid in groups and groups[uid] != label:
                    raise ValueError("Different group in original sample")
                end = "ask" if candidates[uid].text[-1] == "." else "tell"
                size[f"{label}_{end}"] += 1
    if size.total() != len(candidates) or not groups.keys() <= candidates.keys():
        raise ValueError("Incomplete candidates")
    return size


def summaries() -> None:
    """Combine all panels and reweight each direction of the new panel separately."""
    size = population()
    totals: dict[tuple[str, str], defaultdict[str, float]] = defaultdict(
        lambda: defaultdict(float)
    )
    with (WORK / "scores.tsv").open("w", encoding="ascii") as target:
        header = ""
        for name in PANELS:
            with (WORK / f"{name}-scores.tsv").open(encoding="ascii") as data:
                rows = csv.DictReader(data, delimiter="\t")
                keys = rows.fieldnames
                if not keys or tuple(keys[:3]) != ("cohort", "method", "compared_to"):
                    raise ValueError("Unexpected header")
                if not header:
                    header = "\t".join(keys)
                    print("panel", header, sep="\t", file=target)
                if header != "\t".join(keys):
                    raise ValueError("Mismatched headers")
                for row in rows:
                    print(name, *row.values(), sep="\t", file=target)
                    cohort = row["cohort"]
                    if name != KEY or "_" not in cohort:
                        continue
                    direction = cohort.split("_")[1]
                    result = totals[(direction, row["method"])]
                    for field in keys[3:]:
                        result[field] += (
                            size[cohort] * int(row[field]) / int(row["all"])
                        )
    with (WORK / "weighted.tsv").open("w", encoding="ascii") as target:
        print(
            "direction", "method", *next(iter(totals.values())), sep="\t", file=target
        )
        for key, counts in sorted(totals.items()):
            print(*key, *(f"{v:.2f}" for v in counts.values()), sep="\t", file=target)


if __name__ == "__main__":
    summaries()
