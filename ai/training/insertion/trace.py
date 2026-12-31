"""Read the witnesses for a new prompt or a pair in the completed study."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.beyond.run import Writer
from ai.training.completion.evaluate import longest
from ai.training.completion.index import ROOT
from ai.training.insertion.blind import groups
from ai.training.insertion.run import METHODS, generate

if TYPE_CHECKING:
    from ai.training.insertion.run import Trace


def passage(w: Writer, books: list[str], label: str, pos: int) -> None:
    """Print the paragraph number and highlight its recorded origin."""
    if pos < 0:
        return
    table = w.table
    row = table.row(pos)
    start, end = table.starts[row : row + 2]
    words = [
        f"[{table.words[table.text[j]]}]" if j == pos else table.words[table.text[j]]
        for j in range(max(start, pos - 24), min(end - 1, pos + 32))
    ]
    print(label, books[w.book(pos)], "row", row, "position", pos)
    print(" ".join(words))


def explain(w: Writer, books: list[str], prompt: str, trace: Trace) -> None:
    """Show the longest exact run, the original and the inserted interval."""
    body = trace.ending.split()[:-1]
    print(prompt, trace.ending)
    print("Longest run", longest(w.table, w.table.encode(body)), "of", len(body))
    if trace.cue >= 0:
        print(
            "Opening Mass", w.table.words[trace.cue], "new Mass", body[trace.chosen - 1]
        )
    if trace.size:
        print("Added", " ".join(body[trace.start : trace.start + trace.size]))
        print("Other matching surroundings", trace.support)
    for label, pos in (
        ("Before", trace.source),
        ("Addition", trace.donor),
        ("Earlier word 1", trace.first),
        ("Earlier word 2", trace.second),
        ("Other occupied interval", trace.filled),
        ("Other empty interval", trace.empty),
        ("Another book", trace.repeated),
    ):
        passage(w, books, label, pos)


def display(*, prompt: str | None, pair: int, method: str) -> None:
    """Trace the given opening independently or replay a specified pair."""
    writer = Writer.open()
    with (ROOT / "pg19/books.tsv").open(encoding="utf-8") as source:
        books = [line.split()[1] for line in source if line.startswith("train\t")]
    if prompt is not None:
        if method not in {"base", "inside", "direct"}:
            raise ValueError("Choose a recorded pair to see that comparison")
        records, _ = generate(writer, prompt)
        if method in records:
            explain(writer, books, prompt, records[method])
        else:
            print("No qualifying ending.")
        return
    for opening, rows in groups(again=method == "screened")[pair]:
        if method in rows:
            explain(writer, books, opening, rows[method])
        else:
            print(opening, "[no qualifying ending]")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    query = parser.add_mutually_exclusive_group(required=True)
    query.add_argument("--prompt")
    query.add_argument("--pair", type=int, choices=range(48))
    parser.add_argument("--method", choices=(*METHODS, "screened"), default="inside")
    args = parser.parse_args()
    display(prompt=args.prompt, pair=args.pair, method=args.method)
