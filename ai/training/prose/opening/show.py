"""Display the actual source, proposed return and reference at chosen request IDs."""

from __future__ import annotations

import argparse
from bisect import bisect_right
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.corpus.links.lookup import Paragraphs
from ai.training.prose.opening.ledger import DATA, Matrix, Text, decisions, numbers

if TYPE_CHECKING:
    from ai.training.corpus.links.lookup import Page
    from ai.training.prose.opening.ledger import Decision


def credit(p: Page) -> str:
    """Identify the precise source of adapted Wikipedia text."""
    return f"{p.title} contributors {p.url} {p.revision_url}"


def six(at: list[str]) -> str:
    """Distinguish immediate End from an ordinary punctuation position."""
    return " ".join((*at, "[End]")[:6]).casefold()


def frame(row: list[str], q: int, w: int, b: int, c: int) -> str:
    """Print the four intervals of the visible opening or its donor."""
    parts = (row[:w], row[w : w + b], row[w + b : q - c], row[q - c : q])
    return " | ".join(" ".join(part) for part in parts)


def show(split: str, ids: set[int]) -> None:
    """Render the same source paragraphs as the signed decisions and literal reply."""
    print(
        "Adapted from English Wikipedia, CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/"
    )
    matrix = Matrix(DATA)
    train = Text(ROOT / "links" / "index")
    one = numbers(ROOT / "prose" / "literal" / f"{split}.one")
    with Paragraphs(split) as target, Paragraphs("train") as examples:
        for d in decisions(DATA / f"{split}.votes"):
            if d.number not in ids:
                continue
            donor = matrix.site(d.move.index)
            w, _, _, origin = one[d.number * 8 : d.number * 8 + 4]
            row = bisect_right(train.starts, origin) - 1
            start = origin - train.starts[row] + 1
            actual = target.text(d.row).split()
            source = examples.text(donor.row).split()
            print("Request", d.number, credit(target.by_row(d.row)))
            print("Prompt", frame(actual, d.cut, d.width, d.left, d.right))
            print("Witness", credit(examples.by_row(donor.row)))
            print("Source", frame(source, donor.cut, donor.width, d.left, d.right))
            describe(d, w, donor.step)
            raw = source[donor.cut :]
            h = donor.step
            moved = (
                raw[:h] + actual[: d.width] + raw[h + donor.width :] if h < 6 else raw
            )
            print("Source continuation", six(raw))
            print("Moving proposal", six(moved))
            print(
                "Literal",
                six(examples.text(row).split()[start:]),
                credit(examples.by_row(row)),
            )
            print("Reference", six(actual[d.cut :]))
            ids.remove(d.number)
            if not ids:
                break
    if ids:
        raise ValueError(("No eligible frame at", sorted(ids)))


def describe(d: Decision, w: int, h: int) -> None:
    """Expose both possible reasons for using the aligned vote."""
    print("Support", d.repeats, "returning witnesses before holding the interior")
    print("Retained", d.retained.sites, "sites on", d.retained.pages, "articles")
    print("Winner", d.move.votes, "votes", "tied" if d.move.tie else "unique")
    print("L", d.length, "W", w, "return offset", h if h < 6 else "none")
    print("Decision", "moving" if h < 6 or d.length > w else "literal")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("ids", type=int, nargs="+")
    args = parser.parse_args()
    show(args.split, set(args.ids))
