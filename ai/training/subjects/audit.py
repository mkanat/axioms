"""Locate errors in choosing the subject, admitting an answer and ranking it."""

from __future__ import annotations

import argparse
import csv
from collections import Counter

from ai.training.completion.index import ROOT
from ai.training.corpus.encyclopedia import tokenize
from ai.training.definitions.run import Corpus
from ai.training.subjects.report import comparisons
from ai.training.subjects.run import Text, query, select
from ai.training.subjects.study import OUT, contains


def diagnose(book: Corpus, text: Text, source: str, panel: str) -> None:
    """Re-read every original-case article and inspect the reference after ranking."""
    path = OUT / f"{source}-{panel}.tsv"
    with path.open(encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream, delimiter="\t", quoting=csv.QUOTE_NONE))
    total: Counter[str] = Counter()
    table = book.table
    for item, row in zip(comparisons(panel), rows, strict=True):
        focus, candidates = query(book, text, item.prompt)
        options = select(candidates)
        wanted = item.expected
        answer = table.encode(wanted.split())
        prefix = table.encode(tokenize(item.prompt).split())
        total["questions"] += 1
        total["title"] += wanted in book.pages
        total["in_text"] += table.contains(answer)
        total["after2"] += table.contains(prefix[-2:] + answer)
        total["full"] += table.contains(prefix + answer)
        if not focus or not focus.capitals:
            continue
        total["subject"] += 1
        if focus.row != int(row["row"]):
            raise ValueError("Changed subject")
        total["mention"] += contains(book.text(focus.row), answer)
        available = [c for c in candidates if c.title == wanted]
        total["interval"] += bool(available)
        total["capital"] += any(c.upper for c in available)
        eligible = [c for c in available if c.upper and c.usual]
        total["usual"] += bool(eligible)
        total["position"] += any(c.forward >= 2 for c in eligible)
        if row["switch"] == "1":
            choice = options["after"]
            if choice.title != row["primary"]:
                raise ValueError("Changed choice")
            if choice.title == wanted:
                total["hit"] += 1
                if not table.contains(prefix[-choice.forward :] + answer):
                    raise ValueError("Missing signed positions")
                total["from_local"] += contains(
                    book.text(focus.row), prefix[-choice.forward :] + answer
                )
                total["two_local"] += contains(
                    book.text(focus.row), prefix[-2:] + answer
                )
                total["title_only"] += contains(book.text(focus.row), prefix + answer)
    print(source, panel, dict(total), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", choices=["structured", "encyclopedia"])
    source = parser.parse_args().source
    book = Corpus(ROOT / source)
    text = Text(ROOT / source / "train.txt", book)
    for panel in ("atlas", "plain"):
        diagnose(book, text, source, panel)
