"""Try recorded alternatives for a bracketed word or Collection in new text."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import NamedTuple

from ai.training.revisions.meaning.positions import END, START, build
from ai.training.revisions.meaning.requests import numbers, paths

RULES = ("common", "ranked", "near", "aligned", "bridge_first", "joint_first")


class Prompt(NamedTuple):
    """The marked occurrence is assumed to change, with every other word supplied."""

    left: list[str]
    term: str
    right: list[str]

    @classmethod
    def parse(cls, text: str) -> Prompt:
        """Use literal square brackets for the sole proposed replacement."""
        left, _, more = text.partition("[")
        term, end, right = more.partition("]")
        if not end or "[" in more or "]" in left + right:
            raise ValueError(
                "Mark one occurrence, for example 'it happened [prior to] the vote'"
            )
        span = term.split()
        if not 1 <= len(span) <= 3:
            raise ValueError("Mark one to three space-separated words")
        return cls(left.split(), " ".join(span), right.split())

    def question(self, centers: dict[str, int], symbols: dict[str, int]) -> str:
        """Expose exactly four positions and the old spelling."""
        x = centers.get(self.term.casefold(), 0)
        words = ("", START, *self.left)[-2:] + (*self.right, END, "")[:2]
        fields = [x, *(symbols.get(word.casefold(), 0) for word in words)]
        return " ".join(map(str, fields))

    def render(self, new: str) -> str:
        """Show all words but replace only the requested span."""
        return " ".join((*self.left, f"[{new}]", *self.right))


def suggest(folder: Path, items: list[Prompt]) -> None:
    """Apply the identical writer to ordinary visibly marked requests."""
    centers = numbers(folder / "centers")
    symbols = numbers(folder / "forms")
    queries = "".join(p.question(centers, symbols) + "\n" for p in items)
    names = list(centers)
    del centers, symbols
    with TemporaryDirectory() as temp:
        program = build("write", Path(temp))
        lines = subprocess.check_output(
            [program, folder], input=queries, text=True
        ).splitlines()
    header = lines[0].split()
    for item, line in zip(items, lines[1:], strict=True):
        reply = dict(zip(header, map(int, line.split()), strict=True))
        print(item.render(item.term))
        print(
            reply["observed"],
            "observed alternatives,",
            reply["via"],
            "indirect alternatives",
        )
        for rule in RULES:
            chosen = reply[rule]
            print(f"  {rule:12}", item.render(names[chosen]) if chosen else "abstain")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "text",
        nargs="+",
        help="Separate punctuation with spaces, e.g. 'they arrived [prior to] the vote .'",
    )
    parser.add_argument(
        "--pilot", action="store_true", help="use the small development rehearsal"
    )
    args = parser.parse_args()
    _, folder = paths("pilot" if args.pilot else "dev")
    suggest(folder, list(map(Prompt.parse, args.text)))
