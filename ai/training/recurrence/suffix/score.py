"""Count exact wording and distinguish a new answer from a new source row."""

from __future__ import annotations

import argparse
import csv
from collections import Counter
from functools import cache
from itertools import groupby
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT, Index
from ai.training.recurrence.suffix.audit import HORIZON, split
from ai.training.recurrence.survey import DIRECTORY

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.recurrence.suffix.audit import Fields, Words

ARMS = ("whole", "column", "refresh")
LENGTHS = (1, 2, 3, HORIZON)


class Trial(NamedTuple):
    """The predictions, the original wording and the first refresh losing a column."""

    row: int
    cut: int
    actual: Words
    attempts: dict[str, Words]
    first_change: int
    tied: bool


def release(trace: Fields, col: Words, new: Words) -> int:
    """Count written words before the first skipped or newly aligned position."""
    widths = split(trace["refresh_widths"])
    sites = split(trace["refresh_sites"])
    votes = split(trace["refresh_votes"])
    gap = 0
    for j in range(1, len(widths)):
        if widths[j] <= widths[j - 1]:
            gap = j
            break
        if widths[j] != widths[j - 1] + 1 or sites[j] != votes[j - 1]:
            raise ValueError("Unexpected change in witness rows")
    if not gap and len(new) < HORIZON and new[-1]:
        gap = len(new)
    if col != new and (not gap or col[:gap] != new[:gap]):
        raise ValueError("Column choices differ before their evidence changes")
    return gap


def attempts(index: Index, name: str) -> Iterator[Trial]:
    """Use only the lead text and the three suffix predictions for scoring."""
    base = DIRECTORY / "suffix"
    with (
        (ROOT / "encyclopedia" / f"{name}.txt").open(encoding="utf-8") as lines,
        (base / f"{name}.tsv").open(encoding="ascii") as answers,
        (base / f"{name}.evidence").open(encoding="ascii") as evidence,
    ):
        current = -1
        words: Words = ()
        output = csv.DictReader(answers, delimiter="\t")
        traces = csv.DictReader(evidence, delimiter="\t")
        for row, trace in zip(output, traces, strict=True):
            r = int(row["row"])
            q = int(row["cut"])
            while current < r:
                words = (*index.encode(next(lines).split()), 0)
                current += 1
            proposals = {a: split(row[a]) for a in ARMS}
            gap = release(trace, proposals["column"], proposals["refresh"])
            yield Trial(
                r,
                q,
                words[q : q + HORIZON],
                proposals,
                gap,
                int(trace["whole_ties"]) > 1,
            )


def record(c: Counter[str], trial: Trial) -> None:
    """Count all openings, including a short answer ending with End."""
    c["cuts"] += 1
    c["whole_ties"] += trial.tied
    c["revisit"] += bool(trial.first_change)
    c["initial_end"] += trial.actual[0] == 0
    col = trial.attempts["column"]
    new = trial.attempts["refresh"]
    c["changed"] += col != new
    c["short_abstention"] += len(new) < HORIZON and bool(new[-1])
    for a, attempt in trial.attempts.items():
        c[f"end_{a}"] += attempt[0] == 0
        c[f"correct_end_{a}"] += attempt[0] == trial.actual[0] == 0
    for k in LENGTHS:
        truth = trial.actual[:k]
        long_enough = len(truth) == k and bool(truth[-1])
        c[f"actual_{k}"] += long_enough
        for a, attempt in trial.attempts.items():
            if attempt[:k] == truth:
                c[f"all_{k}_{a}"] += 1
                c[f"real_{k}_{a}"] += long_enough
        if long_enough and new[:k] != col[:k]:
            c[f"gain_{k}"] += new[:k] == truth
            c[f"loss_{k}"] += col[:k] == truth


def run(name: str) -> None:
    """Look up every generated uninterrupted six-position Collection."""
    train = Index(ROOT / "encyclopedia" / "index")
    present = cache(train.contains)
    base = DIRECTORY / "suffix"
    counts: Counter[str] = Counter()
    absent: set[Words] = set()
    hits: set[Words] = set()
    with (base / f"{name}.novel").open("w", encoding="ascii") as out:
        for _, examples in groupby(attempts(train, name), lambda x: x.row):
            counts["pages"] += 1
            gain = 0
            for trial in examples:
                record(counts, trial)
                seq = trial.attempts["refresh"]
                truth = trial.actual
                if len(truth) == HORIZON and truth[-1]:
                    gain += int(seq == truth) - int(trial.attempts["column"] == truth)
                if len(seq) < HORIZON or not seq[-1]:
                    continue
                counts["generated"] += 1
                if not present(seq):
                    counts["absent"] += 1
                    absent.add(seq)
                    if seq == truth:
                        hits.add(seq)
                        counts["hits"] += 1
                        print(trial.row, trial.cut, *seq, file=out)
            counts["pages_gained"] += gain > 0
            counts["pages_lost"] += gain < 0
    counts["distinct_absent"] = len(absent)
    counts["distinct_hits"] = len(hits)
    counts["distinct_generated"] = present.cache_info().currsize
    for key, value in sorted(counts.items()):
        print(key, value)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    run(parser.parse_args().split)
