"""Measure the confirmed switch after ten visible positions on the broader sample."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

from ai.training.parallel.articles.breadth.fixed import saved
from ai.training.parallel.articles.breadth.literal import CUT
from ai.training.parallel.articles.breadth.outcomes import Delta, literal
from ai.training.parallel.articles.breadth.targets import known, targets
from ai.training.parallel.articles.forecast import folded
from ai.training.parallel.articles.origins import END, OUT
from ai.training.parallel.articles.positions import query, read, verify, write
from ai.training.parallel.articles.recheck.scan import WORK, all_pages

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.parallel.align import Row
    from ai.training.parallel.articles.admit import Direct
    from ai.training.parallel.articles.breadth.fixed import Choice
    from ai.training.parallel.articles.breadth.targets import Target
    from ai.training.parallel.articles.positions import Cells, Key

GATES = ("triple", "ordered", "recurs")
PAIRS = (
    ("agreement", "whole12"),
    ("length", "whole12"),
    ("confirmed", "whole12"),
    ("confirmed", "agreement"),
    ("confirmed", "length"),
)


class Trial(NamedTuple):
    """One earlier-row alignment and the independently chosen training answers."""

    start: Row
    choice: Choice
    direct: Direct

    def longer(self) -> bool:
        """Require a strictly longer contiguous suffix in training."""
        return self.direct.width > self.choice.suffix

    def keys(self) -> tuple[Key, Key] | None:
        """Only ask for evidence when both generators gave the same result."""
        whole = self.direct.answers["whole12"]
        greedy = self.direct.answers["greedy12"]
        if not self.longer() or whole != greedy:
            return None
        start = self.start[-self.direct.width :]
        return query((), start + whole), query(
            (), start + self.choice.proposals["agreement"]
        )

    def confirmed(self, table: Cells) -> bool:
        """Prefer two-page confirmation and no occurrence of the prior suggestion."""
        keys = self.keys()
        return keys is not None and table[keys[0]] == 2 and table[keys[1]] == 0

    def suggestions(self, change: int) -> dict[str, Row]:
        """Retain the direct answer and all three choices under comparison."""
        local = folded(self.choice.proposals["agreement"])
        whole = self.direct.answers["whole12"]
        return {
            "whole12": whole,
            "agreement": local,
            "length": whole if self.longer() else local,
            "confirmed": whole if change else local,
        }


class Opening(NamedTuple):
    """A complete denominator record. Most have no competing earlier paragraph."""

    page: str
    row: int
    trial: Trial | None


def openings(split: str) -> Iterator[Opening]:
    """Read only existing predictions and explicitly identify all unchanged rows."""
    stream = literal(split)
    for rec in saved(split):
        if rec.choice is None:
            yield Opening(rec.page, rec.row, None)
            continue
        d = next(stream)
        if (d.row, d.cut) != (rec.row, CUT):
            raise ValueError("Incorrect direct request")
        yield Opening(rec.page, rec.row, Trial(rec.start, rec.choice, d))
    if next(stream, None) is not None:
        raise ValueError("Unused direct result")


def requests(split: str) -> Iterator[Key]:
    """Use no author completion in generating or measuring the training keys."""
    for item in openings(split):
        if item.trial:
            yield from item.trial.keys() or ()


def predict(split: str) -> None:
    """Write the external decisions in the full request order before scoring."""
    folder = WORK / split
    write(folder, requests(split))
    all_pages(folder / "keys", folder / "places")
    verify(folder)
    table = read(folder)
    with (folder / "routes").open("w", encoding="ascii") as f:
        for rec in openings(split):
            vote = rec.trial.confirmed(table) if rec.trial else False
            print(rec.row, int(vote), file=f)


@dataclass
class Compare:
    """Credit inactive cases identically for every procedure."""

    pages: Counter[str] = field(default_factory=Counter)
    hits: Counter[str] = field(default_factory=Counter)
    changes: dict[tuple[str, str, str], Delta] = field(
        default_factory=lambda: defaultdict(Delta)
    )

    def add(
        self, item: Opening, flag: int, ref: Row, *, first_only: bool = False
    ) -> None:
        """Count article contributions across all eligible tenth-position cuts."""
        self.pages[item.page] += 1
        if not item.trial:
            if flag:
                raise ValueError("A missing proposal cannot override another one")
            return
        values = item.trial.suggestions(flag)
        if first_only:
            values = {k: v[:1] for k, v in values.items()}
        for gate in item.trial.choice.routes():
            if gate in GATES:
                self.hits[gate] += 1
                for left, right in PAIRS:
                    self.changes[(gate, left, right)].add(
                        item.page, ref, values[left], values[right]
                    )

    def summaries(self) -> Iterator[dict[str, str | int | float]]:
        """Remove influential pages under each measurement's own denominator."""
        heavy = {pg for pg, _ in self.pages.most_common(10)}
        for (gate, left, right), pair in sorted(self.changes.items()):
            yield {
                "gate": gate,
                "method": left,
                "control": right,
                "requests": self.pages.total(),
                "active": self.hits[gate],
                **pair.summary(self.pages, heavy),
            }


def categories(target: Target, seen: dict[str, bool]) -> Iterator[tuple[str, Row]]:
    """Report full and screened results with first-token and six-token checks."""
    yield "all", target.answer
    if target.screened:
        yield "screened", target.answer
        yield "next", target.answer[:1]
        if END not in target.answer:
            yield "six_text", target.answer
        if target.query and not seen[target.query]:
            yield "novel_matched", target.answer


def measure(split: str) -> None:
    """Keep branch effects separate from direct accuracy outside the branch."""
    totals: dict[str, Compare] = defaultdict(Compare)
    seen = known(split)
    with (WORK / split / "routes").open(encoding="ascii") as f:
        for item, t, line in zip(openings(split), targets(split), f, strict=True):
            row, flag = map(int, line.split())
            if row != t.row or row != item.row or flag not in {0, 1}:
                raise ValueError("Incorrect row in score file")
            for panel, ref in categories(t, seen):
                totals[panel].add(item, flag, ref, first_only=panel == "next")
    output = OUT / "results"
    output.mkdir(exist_ok=True, parents=True)
    with (output / f"{split}.confirmation.tsv").open("w", encoding="utf-8") as f:
        header = True
        for panel, counts in totals.items():
            for result in counts.summaries():
                if header:
                    print("panel", *result, sep="\t", file=f)
                    header = False
                print(panel, *result.values(), sep="\t", file=f)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--split", choices=["dev", "test"], default="dev")
    cli.add_argument("--score", action="store_true")
    args = cli.parse_args()
    if args.score:
        measure(args.split)
    else:
        predict(args.split)
