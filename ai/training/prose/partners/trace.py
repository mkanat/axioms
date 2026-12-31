"""Show the training witnesses and source credits for already completed openings."""

from __future__ import annotations

import argparse
from bisect import bisect_right
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.corpus.links.lookup import Paragraphs
from ai.training.prose.partners.independent import PROOF, Evidence
from ai.training.prose.partners.records import integers, panels

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.literal.audit import Words
    from ai.training.prose.partners.records import Panel

ORIGINS = ("pool", "product", "product_repeated", "admitted_twice", "reciprocal")


def excerpt(
    source: Paragraphs, label: str, row: int, relative: int, window: tuple[int, int]
) -> None:
    """Print a short observed span and its original article and revision."""
    left, right = window
    tokens = source.text(row).casefold().split()
    before = " ".join(tokens[max(0, relative - left) : relative])
    after = " ".join(tokens[relative + 1 : relative + 1 + right])
    if relative + 1 + right > len(tokens):
        after += " [End]"
    page = source.by_row(row)
    print(f"{label}   {before} [{tokens[relative]}] {after}")
    print(f"  {page.title}   {page.url}   {page.revision_url}")


class Trace:
    """Follow alternative write decisions back to article and token positions."""

    def __init__(self, base: Path, split: str, wanted: set[int]) -> None:
        """Locate the selected openings independently of any metadata."""
        self.checks = Evidence(base)
        self.starts = integers(base / "prose" / split / "starts")
        self.index = [p - i - 2 for i, p in enumerate(self.starts)]
        work = base / "prose" / "partners"
        self.proofs = {
            row[0]: row[1:]
            for row in PROOF.iter_unpack((work / f"{split}.proofs").read_bytes())
            if row[0] in wanted
        }

    def training(
        self, source: Paragraphs, label: str, pos: int, left: int = 2, right: int = 2
    ) -> None:
        """Project an observed position into the original source paragraph."""
        row = bisect_right(self.checks.starts, pos) - 1
        excerpt(source, label, row, pos - self.checks.starts[row], (left, right))

    def separate(self, source: Paragraphs, p: Panel, proof: Words) -> None:
        """Show each article in a ten-article account of this positive choice."""
        z, page, direct, *sites = proof
        d = p.donors[p.votes["reciprocal"].column - 1]
        if page != d.page:
            raise ValueError("Proof does not describe the winning donor")
        side = 1 - d.page % 2
        f = d.words[0]
        for name, word, wanted in (
            ("x", p.x, [direct, sites[0], sites[2]]),
            ("y", d.y, [sites[1], sites[3]]),
            ("f", f, [sites[4], sites[6]]),
            ("z", z, [sites[5], sites[7]]),
        ):
            skip = {p.left} if name in {"x", "y"} else {p.x, d.y}
            samples = self.checks.profiles.examples(word, side, skip)
            locations = {self.checks.page(pos): pos for pos in samples}
            for i, page_id in enumerate(wanted, start=int(name != "x")):
                position = locations[page_id]
                if page_id == direct and samples[position].right[0] != z:
                    raise ValueError("Missing x z in the selected witness")
                label = "x z" if page_id == direct else f"{name} row {i}"
                self.training(source, label, position)

    def show(self, p: Panel, train: Paragraphs, held: Paragraphs) -> None:
        """Put the author, literal origin and participating donors side by side."""
        row = bisect_right(self.index, p.number) - 1
        print(f"\nOpening {p.number}   earlier width {p.width}   {len(p.donors)} sites")
        excerpt(held, "author", row, p.number - self.index[row], (8, 6))
        self.training(train, "one_col", p.one.column, p.one.width - 1, 6)
        choices: dict[int, list[str]] = {}
        for name in ORIGINS:
            if j := p.votes[name].column:
                choices.setdefault(j - 1, []).append(name)
        for index, names in choices.items():
            d = p.donors[index]
            self.training(train, ", ".join(names), d.position, min(8, p.width), 6)
        if p.number in self.proofs:
            self.separate(train, p, self.proofs[p.number])


def run(base: Path, split: str, wanted: set[int]) -> None:
    """Print selected traces with credit after writing and independence checks."""
    study = Trace(base, split, wanted)
    print("English Wikipedia contributors, case-folded token excerpts, CC BY-SA 4.0")
    print("https://creativecommons.org/licenses/by-sa/4.0/")
    # The pilot takes a prefix of the same whole articles in the original order.
    with Paragraphs("train") as train, Paragraphs(split) as held:
        for p in panels(base / "prose" / "partners", split):
            if p.number in wanted:
                study.show(p, train, held)
                wanted.remove(p.number)
                if not wanted:
                    return
    raise ValueError(f"Ineligible opening numbers {sorted(wanted)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("cuts", nargs="+", type=int)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    run(ROOT / "prose" / "pilot" if args.pilot else ROOT, args.split, set(args.cuts))
