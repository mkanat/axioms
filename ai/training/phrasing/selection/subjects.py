"""Check whether signed choices also switched to a different subject article."""

from __future__ import annotations

import argparse
import csv
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.definitions.run import Corpus
from ai.training.names.run import SOURCES
from ai.training.phrasing.evidence import Request
from ai.training.phrasing.ordering.search import focus
from ai.training.phrasing.score import Trial, tally
from ai.training.phrasing.selection.audit import by_subject
from ai.training.phrasing.selection.run import OUT
from ai.training.phrasing.selection.score import trials
from ai.training.subjects.run import Text, query

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.phrasing.score import Row


def articles(book: Corpus, text: Text, row: Row) -> tuple[int, int]:
    """Compare actual row numbers even when both visible subject spellings match."""
    prompt = row["prompt"]
    ordinary, _ = query(book, text, prompt)
    previous = ordinary.row if ordinary else -1
    title = ordinary.title if ordinary else ""
    other = focus(book, Request(prompt, title, previous, (), []))
    if not other or title != row["subject"] or other.title != row["signed_subject"]:
        raise ValueError("Disagreement with original focus")
    return previous, other.row


def recover(source: str, sample: list[Trial]) -> list[tuple[int, int]]:
    """Recompute both article choices on every eligible question."""
    folder = ROOT / source
    book = Corpus(folder)
    text = Text(folder / "train.txt", book)
    return [
        articles(book, text, t.row) if t.first("ordered") else (-1, -1) for t in sample
    ]


def save(titles: Path, pairs: list[tuple[int, int]], target: Path) -> None:
    """Keep the article headings for checking individual changes of subject."""
    used = {i for pair in pairs for i in pair if i >= 0}
    with titles.open(encoding="utf-8") as stream:
        names = {i: row.rstrip("\n") for i, row in enumerate(stream) if i in used}
    names[-1] = ""
    with target.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(["i", "a", "b", "ordinary", "signed"])
        for i, (a, b) in enumerate(pairs):
            writer.writerow([i, a, b, names[a], names[b]])


def compare(sample: list[Trial], pairs: list[tuple[int, int]]) -> list[Trial]:
    """Explore a further restriction on the original activations."""
    counts: Counter[str] = Counter()
    restricted = []
    for t, (a, b) in zip(sample, pairs, strict=True):
        row = t.row
        same = a >= 0 and a == b
        retained = same and row["active"] == "1"
        restricted.append(Trial(t.question, {**row, "active": str(int(retained))}))
        row["row_only"] = row["ordered"] if same else row["described"]
        row["same_article"] = row["selected"] if retained else row["described"]
        counts["eligible_same"] += same
        if row["active"] != "1":
            continue
        counts["active"] += 1
        counts["same_row"] += same
        if not same:
            counts["same_spelling_different_row"] += (
                row["subject"] == row["signed_subject"]
            )
            counts["gain_on_different"] += t.hit("selected") and not t.hit("described")
            counts["loss_on_different"] += t.hit("described") and not t.hit("selected")
    print("articles", dict(counts))
    return restricted


def audit(source: str) -> None:
    """Compare the original choices, row agreement alone and both together."""
    sample = trials(source)
    pairs = recover(source, sample)
    save(ROOT / source / "train.titles", pairs, OUT / f"{source}-subjects.tsv")
    restricted = compare(sample, pairs)
    print("row condition only", dict(tally(sample, "row_only")))
    print("restrict changes to same row", dict(tally(sample, "same_article")))
    variable, average = by_subject(restricted)
    print("subjects with variable activation", variable)
    print("permuted averages", {key: f"{float(v):.2f}" for key, v in average.items()})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", choices=SOURCES, default="structured")
    audit(parser.parse_args().source)
