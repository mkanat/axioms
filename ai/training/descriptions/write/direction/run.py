"""Write from either edge and compare the whole observed description."""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from contextlib import ExitStack
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.write.channel import Trial, issue
from ai.training.descriptions.write.encode import root
from ai.training.descriptions.write.run import CHECKS, digest
from ai.training.descriptions.write.score import (
    Answer,
    Figures,
    articles,
    trial,
    verify,
)

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path
    from typing import TextIO

ORDERS = ("left", "right", "left_right", "right_left")
OPEN = ("open_left", "fixed_open_left", "open_right", "fixed_open_right", "parallel")


class Detail(NamedTuple):
    """Revision and invention are properties of the proposal alone."""

    pages: int
    revisions: int = 0
    new: int = 0


def events(fields: list[int]) -> dict[str, Detail]:
    """Decode both sets of proposals in the order used for the ledgers."""
    if len(fields) != 20:
        raise ValueError("Expected twenty fields")
    marks = {}
    for suffix, offset in [("_raw", 0), ("", 10)]:
        n = fields[offset]
        marks["whole" + suffix] = Detail(n)
        for i, rule in enumerate(ORDERS, offset + 1):
            marks[rule + suffix] = marks["fixed_" + rule + suffix] = Detail(n)
            marks["replan_" + rule + suffix] = Detail(n, fields[i])
        for i, rule in enumerate(OPEN, offset + 5):
            marks[rule + suffix] = Detail(n, 0, fields[i])
    return marks


@dataclass(slots=True)
class Results:
    """Retain paired first and whole counts and the final Mass of each reply."""

    main: Figures = field(default_factory=Figures)
    last: int = 0
    missing: int = 0
    obtained: int = 0
    changed: int = 0
    times: int = 0
    new: int = 0
    exact_new: int = 0

    def add(self, i: int, gold: Answer, now: Answer, old: Answer, info: Detail) -> None:
        """Treat an unfinished or empty reply as a loss on the final position."""
        self.main.add(i, gold, now, old)
        self.last += now.state == "end" and now.words[-1:] == gold.words[-1:]
        self.missing += not info.pages
        self.obtained += not info.pages and now == gold
        self.changed += info.revisions > 0
        self.times += info.revisions
        self.new += info.new
        self.exact_new += info.new and now == gold

    def record(self) -> dict[str, int]:
        """Publish one table row with all support and transition counts."""
        return {
            **self.main.record(),
            "last": self.last,
            "fallback": self.missing,
            "fallback_hit": self.obtained,
            "changed_length": self.changed,
            "revisions": self.times,
            "new": self.new,
            "exact_new": self.exact_new,
        }


def comparisons(name: str, info: Detail) -> Iterator[tuple[str, str]]:
    """Keep the common baseline and direct changes of length and direction."""
    raw = "_raw" if name.endswith("_raw") else ""
    yield "forward", "left" + raw
    if not raw:
        yield "transfer", name + "_raw"
    if name.startswith("replan_"):
        straight = name.removeprefix("replan_")
        yield "change_length", "fixed_" + straight
        if info.revisions:
            yield "revised", "fixed_" + straight
    if name.startswith("fixed_"):
        yield "keep_length", name.removeprefix("fixed_")
    if name.startswith("open_"):
        yield "handoff", name.removeprefix("open_")


def prior(base: Path, split: str) -> None:
    """Verify all matching breadth controls against their original seals."""
    folder = base / "breadth"
    seal = (folder / f"{split}.blank.sha256").read_text(encoding="utf-8").splitlines()
    controls = {
        "left": "serial",
        "open_left": "reopen",
        "parallel": "parallel",
        "whole": "broad",
    }
    for a, b in controls.items():
        for tag in ("", "_raw"):
            c = "unaltered" if tag and b == "broad" else b + tag
            original = folder / f"{split}.{c}.blank.tsv"
            check = digest(base / "direction" / f"{split}.{a}{tag}.blank.tsv")
            if f"{check}  {original}" not in seal:
                raise ValueError(f"Different control for {a}{tag}")


type Table = dict[tuple[str, str, str], Results]


def write(path: Path, table: Table) -> None:
    """Separate comparisons that use all articles from the subset with revisions."""
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(["group", "rule", "prior", *Results().record()])
        for key, row in sorted(table.items()):
            writer.writerow([*key, *row.record().values()])


def score(base: Path, split: str, *, pilot: bool = False) -> Table:
    """Account for the same request and every proposed answer through closure."""
    folder = base / "direction"
    seal = folder / f"{split}.blank.sha256"
    verify(seal)
    prior(base, split)
    table: Table = defaultdict(Results)
    with ExitStack() as stack:
        evidence = stack.enter_context(
            (folder / f"{split}.blank.events.tsv").open(encoding="utf-8")
        )
        files: dict[str, TextIO] = {}
        for line in seal.read_text(encoding="utf-8").splitlines():
            path = folder / line.split("/")[-1]
            if path.name.endswith(".blank.tsv"):
                files[path.name.split(".")[1]] = stack.enter_context(
                    path.open(encoding="utf-8")
                )
        for i, (paragraph, label) in enumerate(articles(split, pilot=pilot)):
            page, cut, *fields = map(int, next(evidence).split())
            if (page, cut) != (i, 0):
                raise ValueError("Different page")
            details = events(fields)
            answers = trial(files, i, 0)
            if answers.keys() != details.keys():
                raise ValueError("Missing writer")
            if not paragraph or not label:
                continue
            gold = Answer("end", label)
            for name, value in answers.items():
                info = details[name]
                for group, before in comparisons(name, info):
                    table[(group, name, before)].add(
                        i, gold, value, answers[before], info
                    )
        if evidence.readline() or any(f.readline() for f in files.values()):
            raise ValueError("Extra replies")
    write(folder / f"{split}.direction.tsv", table)
    return table


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("issue", "score"))
    parser.add_argument("--split", choices=("dev", "test"), default="dev")
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("Use dev for the rehearsal")
    directory = root(pilot=args.pilot)
    if args.action == "issue":
        source = CHECKS / "pilot" if args.pilot else CHECKS
        issue(
            directory,
            source / f"{args.split}.blank.tsv",
            directory / "direction",
            Trial(args.split),
            area="direction",
        )
    else:
        for (panel, method, _), item in sorted(
            score(directory, args.split, pilot=args.pilot).items()
        ):
            if panel == "forward" and not method.endswith("_raw"):
                report = item.main
                print(
                    method,
                    report.n,
                    report.first,
                    item.last,
                    report.exact,
                    report.gains,
                    report.losses,
                    item.changed,
                    item.new,
                    item.exact_new,
                )
