"""Inspect first gains and losses among the disambiguation checks after scoring."""

from __future__ import annotations

import argparse
from contextlib import ExitStack
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.links.lookup import Paragraphs, References
from ai.training.prose.opening.interior.audit import ballots
from ai.training.prose.opening.interior.meaning.ledger import (
    EXACT,
    RULES,
    questions,
    winners,
)
from ai.training.prose.opening.interior.meaning.report import sets, varied
from ai.training.prose.opening.interior.meaning.run import FOLDER
from ai.training.prose.opening.interior.run import directories
from ai.training.prose.opening.ledger import Matrix, Text
from ai.training.prose.opening.show import credit

if TYPE_CHECKING:
    from ai.training.prose.opening.interior.audit import Ballot
    from ai.training.prose.opening.interior.meaning.ledger import (
        Question,
        Reference,
    )


class Pair(NamedTuple):
    """A comparison already counted in the main panel for its relation."""

    q: Question
    a: Reference
    b: Reference

    def kind(self) -> str:
        """Distinguish gain, loss and a change between two misses."""
        if self.a.key == self.b.key:
            return "same"
        if self.q.key == self.a.key:
            return "gain"
        if self.q.key == self.b.key:
            return "loss"
        return "miss"


def sample(split: str, relation: str, method: str, count: int) -> list[Pair]:
    """Choose the first specified number of gains and losses in request order."""
    seen: set[tuple[int, int]] = set()
    wanted = dict.fromkeys(("gain", "loss"), count)
    output = []
    for q, offers in questions(FOLDER / f"{split}.labels"):
        if not q.flags & EXACT or (q.row, q.position) in seen:
            continue
        choices = dict(sets(q, offers)).get(relation, [])
        if not varied(choices):
            continue
        seen.add((q.row, q.position))
        chosen = winners(choices)
        pair = Pair(q, chosen[0], chosen[RULES.index(method)])
        group = pair.kind()
        if wanted.get(group, 0):
            output.append(pair)
            wanted[group] -= 1
        if not any(wanted.values()):
            break
    return output


def snippet(words: list[str], i: int, width: int) -> str:
    """Show a short local excerpt with the actual display in brackets."""
    return " ".join(
        (
            *words[max(0, i - 5) : i],
            "[",
            *words[i : i + width],
            "]",
            *words[i + width : i + width + 5],
        )
    )


class Show:
    """Attach spelling and source details to a post-scoring inspection."""

    def __init__(self, stack: ExitStack, split: str) -> None:
        """Read only the title directory available for this held-out split."""
        root, opening, _ = directories("full")
        self.records = Matrix(opening)
        self.data = Text(root / "links" / "index")
        self.target = stack.enter_context(References(split))
        self.articles = stack.enter_context(Paragraphs(split))
        self.sources = stack.enter_context(Paragraphs("train"))

    def title(self, key: int) -> str:
        """Display confirmed and unknown destinations without inferring missing titles."""
        if key > self.target.targets:
            return f"key {key} outside the selected title directory"
        to = self.target.target(key)
        return f"{key} {to.title} ({to.status})"

    def case(self, pair: Pair, b: Ballot, method: str) -> None:
        """Expose each occurrence, supporting offsets and actual alignment counts."""
        q = pair.q
        text = self.articles.text(q.row).split()
        i = q.position
        print(
            pair.kind(),
            q.number,
            i,
            self.title(q.key),
            credit(self.articles.by_row(q.row)),
        )
        print(snippet(text, i, q.width))
        for name, v in (("aligned", pair.a), (method, pair.b)):
            site = self.records.site(v.site)
            j = v.at - self.data.starts[site.row]
            row = self.sources.text(site.row).split()
            print(
                name,
                v.site,
                j,
                self.title(v.key),
                credit(self.sources.by_row(site.row)),
            )
            print(snippet(row, j, v.width))
            left = max(b.width + b.a - i, site.width + b.a - j)
            right = min(b.cut - b.z - i, site.cut - b.z - j)
            matches = [
                (d, text[i + d])
                for d in range(left, right)
                if d and text[i + d].casefold() == row[j + d].casefold()
            ]
            if len(matches) != v.aligned:
                raise ValueError(
                    "Source spellings differ from the stored agreement count"
                )
            print(
                "mass",
                v.mass,
                "forward",
                v.aligned,
                "reverse",
                v.reverse,
                "other equal positions",
                matches,
            )


def run(split: str, relation: str, method: str, count: int) -> None:
    """Explain the chosen cases using original article token positions."""
    selected = sample(split, relation, method, count)
    _, _, base = directories("full")
    records = ballots(base / f"{split}.ballots")
    row = next(records)
    print(
        "Adapted from English Wikipedia, CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/"
    )
    with ExitStack() as stack:
        show = Show(stack, split)
        for case in selected:
            while row.number < case.q.number:
                row = next(records)
            if row.number != case.q.number:
                raise ValueError("Missing original interval")
            show.case(case, row, method)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument(
        "--relation",
        choices=("single", "display", "start", "different"),
        default="single",
    )
    parser.add_argument("--control", choices=RULES[1:], default="mass")
    parser.add_argument("--count", type=int, default=1)
    args = parser.parse_args()
    if args.count < 1:
        parser.error("Count must be positive")
    run(args.split, args.relation, args.control, args.count)
