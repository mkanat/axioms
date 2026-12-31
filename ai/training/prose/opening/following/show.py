"""Read a generated continuation and the article text after the scoring pass."""

from __future__ import annotations

import argparse
from bisect import bisect_right
from itertools import chain
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.corpus.links.lookup import Paragraphs
from ai.training.prose.opening.following.records import generated
from ai.training.prose.opening.following.run import VIEWS
from ai.training.prose.opening.ledger import DATA, Matrix, numbers
from ai.training.prose.opening.show import credit, six

if TYPE_CHECKING:
    from ai.training.prose.opening.following.records import Case
    from ai.training.prose.opening.ledger import Tokens


def vocabulary(split: str, selected: list[Case]) -> dict[int, str]:
    """Read just the spellings needed to display the requested outputs."""
    ids: set[int] = set()
    for c in selected:
        ids.update(c.block)
        for reply in c.replies.values():
            ids.update(reply)
    with (
        (ROOT / "links" / "index" / "words").open(encoding="utf-8") as known,
        (ROOT / "prose" / split / "new").open(encoding="utf-8") as new,
    ):
        return {
            i: word.rstrip("\n") or "[end]"
            for i, word in enumerate(chain(known, new))
            if i in ids
        }


def render(c: Case, words: dict[int, str], actual: list[str]) -> None:
    """Show the generated block, each full continuation and the author's text."""
    d = c.d

    def decode(answer: Tokens) -> str:
        return " ".join(words[i] for i in answer) if answer else "[abstention]"

    print("Prompt", *actual[: d.cut])
    print("Generated", decode(c.block))
    print("Support", d.support, "h", d.h, "widths X Y", d.width, d.y)
    if not d.terminal:
        print("Following votes", d.votes, "fixed", d.fixed_votes)
        print(
            "Literal widths", d.literal, "using Y", d.placeholder, "short", d.shortened
        )
        print("Restart switched", c.active)
        for k, answer in c.replies.items():
            print(k, decode(answer))
    first = ([*actual[d.cut :], "[End]"])[: d.g]
    print("Author's block", " ".join(first).casefold())
    if d.cut + d.g <= len(actual):
        print("Author's continuation", six(actual[d.cut + d.g :]))


def selected_cases(
    split: str, view: str, ids: set[int]
) -> tuple[list[Case], dict[int, Tokens]]:
    """Keep the resumed opening vote alongside the first decision."""
    folder = DATA / "following" / split
    selected: list[Case] = []
    restarts: dict[int, Tokens] = {}
    with (folder / f"{view}.live").open(encoding="ascii") as f:
        for case in generated(folder, view):
            line = next(f) if not case.d.terminal else ""
            if case.d.number in ids:
                selected.append(case)
                if case.active:
                    restarts[case.d.number] = tuple(map(int, line.split()))
    missing = ids.difference(c.d.number for c in selected)
    if missing:
        raise ValueError(("No event at", sorted(missing)))
    return selected, restarts


def show(split: str, view: str, ids: set[int]) -> None:
    """Identify the article and the earliest witnesses to the first and next votes."""
    selected, restarts = selected_cases(split, view, ids)
    words = vocabulary(split, selected)
    matrix = Matrix(DATA)
    starts = numbers(ROOT / "links" / "index" / "starts")
    print(
        "Adapted from English Wikipedia, CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/"
    )
    with Paragraphs(split) as target, Paragraphs("train") as examples:
        for c in selected:
            d = c.d
            donor = matrix.site(d.site)
            raw = examples.text(donor.row).split()
            print("Request", d.number, credit(target.by_row(d.row)))
            print("Witness", credit(examples.by_row(donor.row)))
            print("Witness Y", *raw[: donor.width])
            print("From witness cut", *([*raw[donor.cut :], "[End]"])[: d.g + 6])
            render(c, words, target.text(d.row).split())
            if d.number in restarts:
                v = restarts[d.number]
                row = bisect_right(starts, v[8]) - 1
                cut = v[8] - starts[row] + 1
                witness = examples.text(row).split()
                print("Second witness", credit(examples.by_row(row)))
                print("New width", v[2], "return h", v[5], "votes", v[6])
                print("Second Y", *witness[: v[9]])
                print("From second cut", six(witness[cut:]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("ids", type=int, nargs="+")
    parser.add_argument("--view", choices=VIEWS, default="beyond")
    args = parser.parse_args()
    show(args.split, args.view, set(args.ids))
