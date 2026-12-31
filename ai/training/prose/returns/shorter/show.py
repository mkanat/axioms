"""Inspect a development example and the actual positions supporting it."""

from __future__ import annotations

import argparse
from bisect import bisect_right
from typing import TYPE_CHECKING

from ai.training.corpus.links.lookup import Paragraphs
from ai.training.prose.returns.shorter.audit import Review, ledger, words
from ai.training.prose.run import home

if TYPE_CHECKING:
    from ai.training.prose.returns.shorter.audit import Words


def source(book: Paragraphs, row: int) -> None:
    """Identify the exact Wikipedia revision for a displayed use."""
    article = book.by_row(row)
    print(article.title, article.url, article.revision_url, f"paragraph {row}")


def passage(book: Paragraphs, row: int) -> list[str]:
    """Use the same case-folding as the spelling tables."""
    return book.text(row).casefold().split()


class Examples(Review):
    """Look only at movements which the shorter procedure actually issued."""

    def __init__(self) -> None:
        """Read a development ledger, without inspecting any test material."""
        super().__init__("dev", pilot=False)
        self.training = words(home(pilot=False) / "links" / "index" / "starts")
        self.details = {
            a[0]: (a, t)
            for a, t in zip(
                ledger(self.file("additions"), 15),
                ledger(self.file("trace"), 60),
                strict=True,
            )
        }

    def show_mark(self, book: Paragraphs, mark: Words, new: list[str]) -> list[str]:
        """Show one exact earlier span and its displacement from the donor."""
        p, y, v, h = mark
        r = bisect_right(self.training, p) - 1
        source(book, r)
        cut = p + 1 - self.training[r]
        old = y - self.training[r]
        line = passage(book, r)
        phrase = line[old : old + v]
        if phrase != line[cut + h : cut + h + v]:
            raise ValueError("Changed training phrase")
        print(
            "Earlier",
            *line[max(0, old - 1) : old],
            "[",
            *phrase,
            "]",
            *line[old + v : old + v + 1],
        )
        print(
            "Later",
            *line[cut - 3 : cut],
            "|",
            *line[cut : cut + h],
            "[",
            *phrase,
            "]",
            *line[cut + h + v : cut + h + v + 5],
        )
        moved = line[cut : cut + h] + new + line[cut + h + v :]
        return ([*moved, "<End>"])[:6]

    def show(self, i: int, recipient: Paragraphs, book: Paragraphs) -> None:
        """Print the prompt before displaying the actual next six."""
        a, t = self.details[i]
        _, p, x, y, _, _, packed = a[:7]
        w, v, h, _ = packed.to_bytes(4, "little")
        r = bisect_right(self.rows, i) - 1
        line = passage(recipient, r)
        cut = i + 1 - self.rows[r]
        print(
            f"Opening {i}, One width {self.one[8 * i]},"
            f" Three width {self.three[8 * i]}, offset {h}"
        )
        source(recipient, r)
        print("Prompt", *line[:cut])
        print("Confirmation" if not a[13] else "New proposal")
        answer = self.show_mark(book, (p, y, v, h), line[x : x + w])
        for m in (t[4:8], t[8:12]):
            if m[0] and m[0] != p:
                print("Witness")
                self.show_mark(book, m, line[x : x + w])
        self.original(book, i, p)
        print("Issued", *answer)
        print("Actual", *[*line[cut:], "<End>"][:6])

    def original(self, book: Paragraphs, i: int, p: int) -> None:
        """Display the original literal decision and its provenance."""
        u = self.one[8 * i + 3]
        k = bisect_right(self.training, u) - 1
        if u != p:
            print("Original source")
            source(book, k)
        start = u + 1 - self.training[k]
        print("Original", *([*passage(book, k)[start:], "<End>"])[:6])


def main() -> None:
    """Inspect the examples or any other issued development request."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "requests", type=int, nargs="*", default=[9583561, 4429728, 14203]
    )
    args = parser.parse_args()
    study = Examples()
    print(
        "Text adapted from Wikipedia contributors, CC BY-SA 4.0, https://creativecommons.org/licenses/by-sa/4.0/"
    )
    with Paragraphs("dev") as recipient, Paragraphs("train") as donors:
        for i in args.requests:
            study.show(i, recipient, donors)


if __name__ == "__main__":
    main()
