"""Complete factual prompts and display both rows that support a name."""

from __future__ import annotations

import argparse
from array import array
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.corpus.encyclopedia import tokenize
from ai.training.definitions.run import Corpus, propose
from ai.training.subjects.run import Text
from ai.training.subjects.study import proposals, response

if TYPE_CHECKING:
    from ai.training.completion.index import Index


def witness(table: Index, mass: list[int]) -> tuple[int, int]:
    """Find a concrete occurrence using the least populated consecutive triple."""
    if len(mass) < 3 or min(mass) <= 0:
        raise ValueError("Expected at least three known positions")
    offset, positions = min(
        ((i, table.witnesses(mass[i : i + 3], 3)) for i in range(len(mass) - 2)),
        key=lambda p: len(p[1]),
    )
    query = array("I", mass)
    for last in positions:
        at = last - offset - 2
        if at >= 0 and table.text[at : at + len(mass)] == query:
            row = table.row(at)
            return row, at - table.starts[row]
    raise ValueError("No occurrence of this Collection")


def explain(book: Corpus, text: Text, prompt: str) -> list[str]:
    """Show one prediction and differentiate the name and placement witnesses."""
    result = response(book, text, prompt)
    answer = result["primary"]
    if not answer:
        return [f"{prompt} [no proposal]"]
    lines = [f"{prompt} [{answer}]"]
    if result["switch"] == "0":
        rows = propose(book, prompt).rows
        best = max(rows, key=lambda r: r.ranks()["combined"])
        if best.answer != answer:
            raise ValueError("Changed title")
        lines.append(f"Title from row {best.row}  {' '.join(text.row(best.row))}")
        return lines
    focus, choices = proposals(book, text, prompt)
    offer = choices["after"]
    if not focus or offer.title != answer:
        raise ValueError("Changed subject or answer")
    table = book.table
    sequence = tokenize(prompt).split()[-offer.forward :] + answer.split()
    row, at = witness(table, table.encode(sequence))
    lead = text.row(focus.row)
    left = lead[max(0, offer.at - 12) : offer.at]
    right = lead[offer.at + offer.size : offer.at + offer.size + 12]
    lines.extend(
        [
            f"Subject in row {focus.row}  {focus.title}",
            f"Name at {offer.at}  {' '.join(left)} [{answer}] {' '.join(right)}",
            f"Placement in row {row} at {at}  {' '.join(sequence)}",
        ]
    )
    return lines


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prompt", nargs="+")
    parser.add_argument(
        "--source", choices=["structured", "encyclopedia"], default="structured"
    )
    args = parser.parse_args()
    folder = ROOT / args.source
    book = Corpus(folder)
    text = Text(folder / "train.txt", book)
    for question in args.prompt:
        print(*explain(book, text, question), sep="\n", end="\n\n")
