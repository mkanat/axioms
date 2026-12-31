"""After scoring, exchange just the learned neighbor spellings between snapshots."""

from __future__ import annotations

import argparse
import csv
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.phrasing.ordering.rank import choices
from ai.training.phrasing.ordering.run import OUT, Reader, best
from ai.training.phrasing.ordering.score import read_trials
from ai.training.phrasing.ordering.search import focus
from ai.training.phrasing.score import saved, tally

if TYPE_CHECKING:
    from ai.training.phrasing.ordering.rank import Rank
    from ai.training.phrasing.score import Row


def predict(reader: Reader, target: Row, other: Row) -> str:
    """Reapply the donor's positions in the target corpus with the same ranking."""
    if target["prompt"] != other["prompt"]:
        raise ValueError("Different inputs")
    words = other["first"], other["second"]
    if words == (target["first"], target["second"]):
        return target["ordered"]
    request = reader.study.question(target["prompt"])
    source = focus(reader.book, request)
    if not source:
        return ""
    if str(source.row) != target["row"] or source.title != target["subject"]:
        raise ValueError("Subject choice changed")
    a, b = reader.book.table.encode(words)
    if min(a, b) <= 0:
        return ""
    scores: dict[str, Rank] = {}
    for candidate, rows in reader.pool(source, (a, b)).rows:
        rank = choices(rows, (a, b), old=False)["ordered"]
        if rank > scores.get(candidate.title, ()):
            scores[candidate.title] = rank
    return best(scores)


def compare(source: str) -> None:
    """Keep all prompts and count how many would receive a different answer."""
    donor = "encyclopedia" if source == "structured" else "structured"
    target = saved(OUT / f"{source}-test.tsv")
    other = saved(OUT / f"{donor}-test.tsv")
    reader = Reader(ROOT / source)
    path = OUT / f"{source}-transfer.tsv"
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(["i", "prompt", "joint", "ordered", "transfer"])
        for t, d in zip(target, other, strict=True):
            result = predict(reader, t, d)
            writer.writerow([t["i"], t["prompt"], t["joint"], t["ordered"], result])
    trials = read_trials(path, "test")
    print(source, dict(tally(trials, "transfer")))
    print("changed", sum(t.first("transfer") != t.first("ordered") for t in trials))
    print(
        "by phrasing", *(sum(t.hit("transfer") for t in trials[i::4]) for i in range(4))
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", choices=["structured", "encyclopedia"])
    compare(parser.parse_args().source)
