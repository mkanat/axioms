"""Check the three-way position choice on openings with new blind judgments."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.utterances import judgments, readings, walking
from ai.training.utterances.measure import cases, predictions
from ai.training.utterances.observe import OUT
from ai.training.utterances.readings import distribute, merge, prepare
from ai.training.utterances.study import Trial, panel
from ai.training.utterances.walking import Step, decisions, grades, score

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.utterances.readings import Display

SLOTS = 10
FOLDER = OUT / "checked-readers"
KEY = Path(__file__).with_name("replication.tsv")


def independent() -> Iterator[tuple[str, Step]]:
    """Require a new component at each cut and exclude the original panel."""
    seen = {q.group for q in panel("test", 4)}
    for width in (5, 6, 7, 3):
        items = panel("test", width)
        for q, row in cases(OUT, items, f"test-{width}", earlier=False):
            if q.group not in seen and row["walk"] != row["oneway"]:
                yield "tatoeba", Step(q, row)
        seen.update(q.group for q in items)
    with (OUT / "prose-4.tsv").open(encoding="utf-8") as stream:
        for line, row in zip(stream, predictions(OUT / "books-4.tsv"), strict=True):
            owner, group, prompt, target, _, direct, updated, *_ = line.rstrip(
                "\n"
            ).split("\t")
            if (prompt, direct, updated) != (row["prompt"], row["oneway"], row["walk"]):
                raise ValueError("Mismatched book predictions")
            if direct != updated:
                yield (
                    "books",
                    Step(
                        Trial(int(row["uid"]), int(group), owner, prompt, target), row
                    ),
                )


def choices() -> dict[str, list[Step]]:
    """Screen every displayed utterance against all prior blind studies."""
    blocked = {
        line.split()[0]
        for p in (readings.KEY, judgments.KEY, walking.KEY)
        for line in p.read_text(encoding="utf-8").splitlines()
    }
    result: dict[str, list[Step]] = defaultdict(list)
    sizes: Counter[str] = Counter()
    for label, entry in independent():
        sizes[label] += 1
        codes = {d.code for d in entry.displays()}
        if codes.isdisjoint(blocked):
            result[label].append(entry)
            blocked.update(codes)
    for label, rows in result.items():
        print(label, "retained", len(rows), "of", sizes[label])
    return result


def displays() -> Iterator[Display]:
    """Present one alternative per reader for each distinct prompt."""
    for group in choices().values():
        for step in group:
            yield from step.displays()


def report() -> None:
    """Check that the complete grade set covers these exact choices."""
    ratings = grades(KEY)
    seen = set()
    results: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    for label, examples in choices().items():
        for entry, options in zip(examples, decisions(examples), strict=True):
            marks = {}
            for record in entry.displays():
                marks[record.method] = ratings[record.code]
                seen.add(record.code)
            for method, rule in options.items():
                score(results[(label, method)], entry, rule, marks)
    if seen != ratings.keys():
        raise ValueError("The display set changed")
    for key, stats in results.items():
        print(*key, dict(stats))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=("prepare", "merge", "report"))
    task = parser.parse_args().task
    if task == "prepare":
        prepare(distribute(displays(), SLOTS), FOLDER)
    elif task == "merge":
        merge(distribute(displays(), SLOTS), FOLDER, KEY)
    else:
        report()
