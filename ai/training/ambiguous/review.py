"""Ask skeptical readers to recheck whole passages without disclosing grades."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.ambiguous.openings import openings, prepare, read
from ai.training.ambiguous.score import displays, interpret, rows
from ai.training.beyond.judge import batches
from ai.training.beyond.strict import PASS, accepted
from ai.training.completion.evaluate import key

if TYPE_CHECKING:
    from ai.training.ambiguous.openings import Opening, Scores
    from ai.training.beyond.judge import Grouped
    from ai.training.beyond.score import Rows


def inspect(
    items: list[Opening], groups: Rows, grades: dict[str, Scores], strict: Scores
) -> None:
    """Confirm earlier positives only when both new judgments also approve."""
    confirmed = {tag for tag, pair in strict.items() if pair == ("Y", "Y")}
    initial = grades["passages"]
    print("review", Counter((initial[tag] == PASS, tag in confirmed) for tag in strict))
    for arm, records in groups.items():
        counts: Counter[str] = Counter()
        for j, r in enumerate(records):
            counts["attempts"] += 1
            if not r.second or initial[key(r.display)] != PASS:
                continue
            counts["whole"] += 1
            if key(r.display) not in confirmed:
                continue
            counts["confirmed"] += 1
            a = interpret(items[j], items[j ^ 1], r.first, grades["first"], later=False)
            b = interpret(
                items[j], items[j ^ 1], r.second, grades["second"], later=True
            )
            counts["joint"] += a.reading == b.reading == "right"
            print(arm, r.case, a.reading, b.reading)
        print(arm, dict(counts))


def original(items: list[Opening]) -> tuple[Rows, dict[str, Scores]]:
    """Reunite all judgments on the first group of nouns."""
    base = rows(items)
    extra = rows(items, positions=True)
    groups = {**base, **extra}
    initial = displays(items, base)
    fresh = displays(items, extra, initial)
    grades = {
        name: read(name, initial[name]) | read("extra-" + name, fresh[name])
        for name in initial
    }
    return groups, grades


def main(*, blind: bool, repeat: bool = False) -> None:
    """Recheck all unanimous passes plus the same number of other passages."""
    items = openings(repeat=repeat)
    if repeat:
        groups = rows(items, repeat=True)
        grades = {
            name: read("new-" + name, parts)
            for name, parts in displays(items, groups).items()
        }
    else:
        groups, grades = original(items)
    values = {key(r.display): r.display for g in groups.values() for r in g if r.second}
    targets = {i.text: i.x for i in items}
    grouped: Grouped = defaultdict(dict)
    for tag, text in accepted(values, grades["passages"]).items():
        grouped[targets[text.split("\t")[0]]][tag] = text
    if not grouped:
        print("No unanimous passage passes to review")
        return
    parts = batches(grouped, n=max(map(len, grouped.values())))
    name = "new-strict" if repeat else "strict"
    if blind:
        prepare(name, parts)
    else:
        inspect(items, groups, grades, read(name, parts))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blind", action="store_true")
    parser.add_argument("--repeat", action="store_true")
    args = parser.parse_args()
    main(blind=args.blind, repeat=args.repeat)
