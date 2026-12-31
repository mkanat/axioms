"""Mask and check one new reader assignment per group per session."""

from __future__ import annotations

import argparse
from collections import defaultdict
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.bridges.readings import CODES, JUDGES
from ai.training.bridges.select.fresh import panels
from ai.training.bridges.select.predict import FOLDER
from ai.training.completion.evaluate import key
from ai.training.interiors.display import parse

if TYPE_CHECKING:
    from ai.training.bridges.meaning import Grade
    from ai.training.bridges.readings import Display

HERE = Path(__file__).parent
BLIND = FOLDER / "readers"
SIZES = {"initial": 18, "review": 6}


def packet(items: list[Display], phase: str, judge: str) -> dict[str, list[str]]:
    """Balance lengths while keeping all other edits of a quartet hidden."""
    pool: dict[int, list[Display]] = defaultdict(list)
    for item in items:
        pool[item.group].append(item)
    result: dict[str, list[str]] = {
        f"{phase}-{judge}-{i:02d}": [] for i in range(SIZES[phase])
    }
    order = sorted(pool, key=lambda k: (-len(pool[k]), key(f"{judge}/{k}")))
    for group in order:
        names = sorted(result, key=lambda n: (len(result[n]), key(f"{n}/{group}")))
        choices = sorted(pool[group], key=lambda d: key(judge + d.label()))
        if len(names) < len(choices):
            raise ValueError("Some quartets would repeat")
        for name, d in zip(names, choices, strict=False):
            result[name].append(d.text(judge))
    for name, rows in result.items():
        rows.sort(key=lambda r: key(name + r))
    return result


def ratings(items: list[Display], phase: str) -> dict[str, Grade]:
    """Replay the archived grades only on exactly the intended displays."""
    expected = {d.label() for d in items}
    if len(expected) != len(items):
        raise ValueError("Duplicate display")
    data = (HERE / f"{phase}.tsv").read_text(encoding="utf-8").splitlines()
    rows = [line.split("\t") for line in data]
    marks = [
        parse([f"{row[0]}\t{row[i]}" for row in rows], expected, CODES) for i in (1, 2)
    ]
    return {label: (marks[0][label], marks[1][label]) for label in expected}


def review(items: list[Display], marks: dict[str, Grade]) -> list[Display]:
    """Mask every double S with equally many other decisions."""
    yes = [d for d in items if marks[d.label()] == ("S", "S")]
    no = [d for d in items if marks[d.label()] != ("S", "S")]
    if len(yes) > len(no):
        raise ValueError("Too few other judgments")
    return yes + sorted(no, key=lambda d: key("further/" + d.label()))[: len(yes)]


def prepare(items: list[Display], phase: str) -> None:
    """Write only local packets. Do not show a reader any other assignment."""
    BLIND.mkdir(exist_ok=True)
    for judge in JUDGES:
        for name, lines in packet(items, phase, judge).items():
            (BLIND / f"{name}.tsv").write_text(
                "\n".join(lines) + "\n", encoding="utf-8"
            )
            print(name, len(lines))


def gather(items: list[Display], phase: str) -> None:
    """Reject partial, invalid or mismatched ratings before saving grades."""
    results = []
    for judge in JUDGES:
        labels = {}
        for name, lines in packet(items, phase, judge).items():
            expected = {s.split("\t")[0] for s in lines}
            data = (BLIND / f"{name}.ratings").read_text(encoding="utf-8").splitlines()
            labels.update(parse(data, expected, CODES))
        if len(labels) != len(items):
            raise ValueError("Missing displays")
        results.append(labels)
    with (HERE / f"{phase}.tsv").open("w", encoding="utf-8") as f:
        for label in sorted(results[0]):
            print(label, results[0][label], results[1][label], sep="\t", file=f)
    grades = ratings(items, phase)
    print(phase, len(grades), sum(a == b for a, b in grades.values()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=SIZES)
    parser.add_argument("--gather", action="store_true")
    args = parser.parse_args()
    entries = panels()
    if args.phase == "review":
        entries = review(entries, ratings(entries, "initial"))
    if args.gather:
        gather(entries, args.phase)
    else:
        prepare(entries, args.phase)
