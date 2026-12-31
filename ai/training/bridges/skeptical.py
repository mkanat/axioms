"""Re-read reported preservation in complete book sentences under a stricter rule."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.bridges.meaning import collect, level
from ai.training.bridges.readings import BLIND, CODES, HERE, JUDGES, read_grades
from ai.training.bridges.rewrite import readings, sample
from ai.training.bridges.sets import ORDERS, read
from ai.training.completion.evaluate import key
from ai.training.interiors.display import parse

if TYPE_CHECKING:
    from ai.training.bridges.readings import Display


def select(items: list[Display]) -> list[Display]:
    """Hide all double approvals among equally many other decisions."""
    original = collect(items, "books")
    selected = []
    other = []
    for d in items:
        if level(original[d.group][d.edge]) == 3:
            selected.append(d)
        else:
            other.append(d)
    return (
        selected
        + sorted(other, key=lambda r: key("again" + r.label()))[: len(selected)]
    )


def files(items: list[Display], judge: str) -> dict[str, list[str]]:
    """Balance the four batches without exposing alternate answers."""
    pool: dict[int, list[Display]] = defaultdict(list)
    for item in items:
        pool[item.group].append(item)
    packets: dict[str, list[str]] = {f"review-{judge}-{i}": [] for i in range(4)}
    spread = sorted(pool, key=lambda g: (-len(pool[g]), key(f"{g}/{judge}")))
    for g in spread:
        names = sorted(packets, key=lambda n: (len(packets[n]), key(f"{n}/{g}")))
        for n, d in zip(names, pool[g], strict=False):
            packets[n].append(d.text(judge))
    for name, lines in packets.items():
        lines.sort(key=lambda line: key(name + line))
    return packets


def prepare(items: list[Display], *, save: bool) -> None:
    """Prepare a masked review or recover the two independently assigned ratings."""
    marked = []
    for judge in JUDGES:
        labels = {}
        for name, lines in files(items, judge).items():
            if save:
                data = (
                    (BLIND / f"{name}.ratings").read_text(encoding="utf-8").splitlines()
                )
                labels.update(parse(data, {s.split()[0] for s in lines}, CODES))
            else:
                (BLIND / f"{name}.tsv").write_text(
                    "\n".join(lines) + "\n", encoding="utf-8"
                )
        marked.append(labels)
    if save:
        with (HERE / "strict.tsv").open("w", encoding="utf-8") as f:
            for label in sorted(marked[0]):
                f.write(f"{label}\t{marked[0][label]}\t{marked[1][label]}\n")


def audit(items: list[Display]) -> None:
    """Retain an initial approval only when both skeptics agree."""
    groups = read()
    original = collect(items, "books")
    subset = select(items)
    later = read_grades(subset, "strict")
    print(len(later), "exact agreement", sum(a == b for a, b in later.values()))
    total: Counter[tuple[bool, bool, bool]] = Counter()
    for d in subset:
        chosen = tuple(sorted(d.edge)) in ORDERS[groups[d.group].winner]
        approved = level(original[d.group][d.edge]) == 3
        again = level(later[d.label()]) == 3
        total[(chosen, approved, again)] += 1
        if approved and not again:
            print(d.group, d.edge, later[d.label()])
    print(dict(total))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--make", action="store_true")
    parser.add_argument("--gather", action="store_true")
    args = parser.parse_args()
    cases = readings(sample())
    if args.make:
        prepare(select(cases), save=False)
    else:
        if args.gather:
            prepare(select(cases), save=True)
        audit(cases)
