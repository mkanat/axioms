"""Hold the cue, candidates and exposure fixed while varying how positions count."""

from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.facts.contrast.run import OUT, SOURCES
from ai.training.facts.contrast.score import Case, cases, tally
from ai.training.facts.encyclopedia import WORK, Projection, segments
from ai.training.facts.run import CONTRAST, TEMPLATE, cue_positions, masses, winners

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.facts.contrast.run import Predictions
    from ai.training.facts.run import Pair, Relation, Scores


def frequency(articles: Iterable[str], cues: set[str]) -> Counter[Pair]:
    """Count qualifying segments for Y, even if the position always repeats."""
    counts: Counter[Pair] = Counter()
    for article in articles:
        text = article.casefold()
        if not any(cue in text for cue in cues):
            continue
        for line in segments(article):
            for cue in cues.intersection(line.casefold().split()):
                counts.update({(cue, y) for y, _ in cue_positions(masses(line), cue)})
    return counts


def choose(
    table: Projection, names: list[str], relation: Relation, counts: Counter[Pair]
) -> Iterator[Predictions]:
    """Replace just the distinct position count in the original role rule."""
    for _, scores in table.predict(names, relation, None):
        choices: dict[str, Scores] = {
            "role": scores["role"],
            "unsigned": {},
            "segments": {},
            "capped": {},
        }
        for y, value in scores["role"].items():
            key = relation.cue, y
            positions = table.data.roles[key]
            basis = value / len(positions)
            n = counts[key]
            if n <= 0:
                raise ValueError("Role position lacks a segment")
            choices["unsigned"][y] = basis * len({abs(i) for i in positions})
            choices["segments"][y] = basis * n
            choices["capped"][y] = basis * min(n, 10)
        yield {key: winners(values) for key, values in choices.items()}


def report(rows: list[Case]) -> None:
    """Use the original hit measures and pair each comparison with role."""
    print(len(rows), "places")
    print("method capital largest both opposite same ties gained lost vs role")
    for name in rows[0].choices:
        result = tally(rows, name, baseline="role")
        keys = ("capital", "largest", "both", "crossed", "same", "ties", "gain", "loss")
        print(name, *(result[k] for k in keys))


def compare(source: str) -> None:
    """Reuse the same positions and confirm every original role answer."""
    rows = cases(source, article=False)
    names = [r.place.name for r in rows]
    with TemporaryDirectory(dir=OUT) as folder:
        table = Projection(
            WORK.parent / source / "train.txt", Path(folder), set(names), ends=True
        )
        [first], [second] = table.discover([TEMPLATE, CONTRAST], [names])
        table.gather([first, second])
        counts = frequency(table.articles(), {first.cue, second.cue})
        if counts.keys() != table.data.roles.keys():
            raise ValueError("Different candidate support between controls")
        a = choose(table, names, first, counts)
        b = choose(table, names, second, counts)
        results = []
        for trial, cap, big in zip(rows, a, b, strict=True):
            options = {k: (cap[k], big[k]) for k in cap}
            if trial.choices["role"] != options["role"]:
                raise ValueError("Cannot reproduce role answer")
            results.append(Case(trial.place, trial.capital, trial.largest, options))
        report(results)
        report([r for r, t in zip(results, rows, strict=True) if t.unsupported()])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", choices=SOURCES, default="structured")
    compare(parser.parse_args().source)
