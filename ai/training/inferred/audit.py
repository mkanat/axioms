"""Trace the source row of each hit using only that run's heading file."""

from __future__ import annotations

import argparse
import csv
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.corpus.encyclopedia import tokenize
from ai.training.definitions.run import Corpus, first, readings
from ai.training.definitions.study import hits
from ai.training.inferred.collisions import RUNS, folder_for, resolve
from ai.training.inferred.prepare import OUT
from ai.training.inferred.report import panels

if TYPE_CHECKING:
    from ai.training.definitions.run import Rank
    from ai.training.definitions.study import Trial
    from ai.training.subjects.report import Response


def method(panel: str) -> str:
    """Score each test by the procedure it was designed to evaluate."""
    return "primary" if panel in {"atlas", "plain"} else "combined"


def direct(book: Corpus, words: list[str], guess: str) -> tuple[int, list[str]]:
    """Replay the Definitions ranking and locate the strongest witness."""
    observations, _ = readings(book, [w.casefold() for w in words])
    scores: dict[str, Rank] = {}
    for item in observations:
        rank = item.ranks()["combined"]
        scores[item.answer] = max(scores.get(item.answer, ()), rank)
    answers = first(scores)
    if guess != (answers[0] if answers else ""):
        raise ValueError("Changed combined answer")
    # The final component of the original rank breaks ties by row number.
    return (-scores[guess][-1] if guess else -1), answers


def inspect(book: Corpus, panel: str, trial: Trial, row: Response) -> dict[str, str]:
    """Collect a provenance record. Include all misses in coverage checks."""
    target = trial.expected
    words = tokenize(trial.prompt).split()
    prefix = book.table.encode(words)
    answer = book.table.encode(target.split())
    chosen = method(panel)
    prediction = row[chosen]
    switched = chosen == "primary" and row["switch"] == "1"
    origin = -1
    rank = ""
    if switched:
        origin = int(row["row"])
    elif panel == "fresh" or prediction == target:
        origin, answers = direct(book, words, prediction)
        rank = str(hits(answers, target, "combined"))
    heading = row["subject"] if switched else prediction
    if origin >= 0 and book.names[origin] != heading:
        raise ValueError("Mismatched heading and lead")
    return {
        "panel": panel,
        "i": row["i"],
        "prompt": trial.prompt,
        "target": target,
        "prediction": prediction,
        "correct": str(int(prediction == target)),
        "switch": str(int(switched)),
        "subject": row["subject"],
        "focus": row["row"],
        "origin": str(origin),
        "heading": heading,
        "title": str(int(target in book.pages)),
        "seen": str(int(book.table.contains(prefix + answer))),
        "after3": str(int(book.table.contains(prefix[-3:] + answer))),
        "after1": str(int(book.table.contains(prefix[-1:] + answer))),
        "rank": rank,
    }


def audit(cut: str) -> None:
    """Review the completed run. The two inferred cuts need no supplied titles."""
    folder = folder_for(cut)
    book = Corpus(folder)
    resolve(cut, book, folder)
    records: list[dict[str, str]] = []
    for panel, trials, rows in panels(cut):
        counts: Counter[str] = Counter()
        for trial, row in zip(trials, rows, strict=True):
            record = inspect(book, panel, trial, row)
            records.append(record)
            counts["questions"] += 1
            counts["eligible"] += int(record["title"])
            counts["full"] += int(record["seen"])
            counts["five"] += panel == "fresh" and int(record["rank"]) > 0
            if record["correct"] == "1":
                counts["hits"] += 1
                counts["unseen"] += record["seen"] == "0"
                counts["new3"] += record["after3"] == "0"
                counts["new1"] += record["after1"] == "0"
                counts["subject"] += int(record["switch"])
        print(cut, panel, dict(counts), flush=True)
    with (OUT / cut / "audit.tsv").open("w", encoding="utf-8") as output:
        writer = csv.DictWriter(
            output,
            fieldnames=list(records[0]),
            delimiter="\t",
            quoting=csv.QUOTE_NONE,
            quotechar=None,
        )
        writer.writeheader()
        writer.writerows(records)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cuts", nargs="+", choices=RUNS)
    for choice in parser.parse_args().cuts:
        audit(choice)
