"""After all decisions, ask which target rows their own witnesses can support."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from contextlib import ExitStack
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.write.channel import Reader
from ai.training.descriptions.write.encode import root
from ai.training.descriptions.write.run import CHECKS
from ai.training.descriptions.write.score import Answer, articles, trial, verify

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path
    from typing import TextIO

    from ai.training.descriptions.write.score import Words

POOLS = ("shared", "repeated", "less", "unaltered", "wider", "broad")
COMPARISONS = {
    "shared": ("shared", "", "reopen_raw"),
    "repeated": ("repeated", "", "reopen"),
    "less": ("less", "", ""),
    "unaltered": ("shared_wider", "breadth/parallel_raw", "breadth/reopen_raw"),
    "wider": ("wider", "", ""),
    "broad": ("breadth/broad", "breadth/parallel", "breadth/reopen"),
}
COLUMNS = (
    "any_mass",
    "from_start",
    "from_end",
    "joint",
    "chain",
    "chain_two",
    "joint_chain",
)


class Case(NamedTuple):
    """A possible answer and the decisions from three different votes."""

    pages: int
    first: int
    flags: int
    votes: int
    winning: int
    elected: int
    parallel: int
    reopen: int
    novel: int

    def result(self) -> dict[str, int]:
        """Distinguish proposals that could have won from those broken by ties."""
        allowed = {k: int(bool(self.flags & (1 << i))) for i, k in enumerate(COLUMNS)}
        return {
            "pages": 1,
            "fallback": int(not self.pages),
            "fallback_hit": int(not self.pages and self.elected),
            "first": self.first,
            **allowed,
            "both": allowed["from_start"] * allowed["from_end"],
            "whole": int(self.votes > 0),
            "several": int(self.votes > 1),
            "tied_miss": int(
                self.votes > 0 and self.votes == self.winning and not self.elected
            ),
            "outvoted": int(0 < self.votes < self.winning),
            "elected": self.elected,
            "parallel": self.parallel,
            "reopen": self.reopen,
            "parallel_new": self.novel & 1,
            "parallel_new_hit": self.parallel * (self.novel & 1),
            "reopen_new": self.novel >> 1,
            "reopen_new_hit": self.reopen * (self.novel >> 1),
        }


def records(fields: tuple[int, ...]) -> Iterator[tuple[str, Case]]:
    """Decode only a fixed number of integer diagnostics from the scorer."""
    stride = len(Case._fields)
    if len(fields) != len(POOLS) * stride:
        raise ValueError("Incomplete possibility table")
    for i, name in enumerate(POOLS):
        yield name, Case(*fields[i * stride : (i + 1) * stride])


def groups(inventory: dict[str, str], target: Words) -> Iterator[str]:
    """Separate a local construction from invention relative to all available text."""
    yield "pairs"
    if len(target) >= 6:
        yield "long"
    if inventory["train_description"] == "0":
        yield "outside_labels"
    if all(
        inventory[x] == "0"
        for x in ("train_description", "inside_description", "prose", "local")
    ):
        yield "unseen"
        if all(w.isalpha() for w in target):
            yield "letters_unseen"
        if int(inventory["pieces"]) >= 3:
            yield "several_pieces"


def check(
    page: int, rule: str, case: Case, words: Words, prior: dict[str, Answer]
) -> None:
    """Require agreement with every row of the previously sealed comparisons."""
    for name, flag in zip(
        COMPARISONS[rule], (case.elected, case.parallel, case.reopen), strict=True
    ):
        if name and (prior[name] == Answer("end", words)) != bool(flag):
            raise ValueError((page, name, "Earlier writer disagrees"))


def certificates(base: Path, split: str, *, pilot: bool) -> None:
    """Require both stages of writing to be closed before inspecting labels."""
    for folder in (base, base / "breadth"):
        for step in ("blank", "prefix"):
            verify(folder / f"{split}.{step}.sha256")
    verify(base / "again" / f"{split}.blank.sha256")
    if not pilot:
        for step in (10, 100):
            verify(base / "scale" / str(step) / f"{split}.blank.sha256")


def streams(stack: ExitStack, base: Path, split: str) -> dict[str, TextIO]:
    """Keep names distinct across the original rules and the breadth experiment."""
    files: dict[str, TextIO] = {}
    for names in COMPARISONS.values():
        for name in names:
            if not name or name in files:
                continue
            folder, _, label = name.rpartition("/")
            path = base / folder / f"{split}.{label}.blank.tsv"
            files[name] = stack.enter_context(path.open(encoding="utf-8"))
    return files


type Totals = dict[tuple[str, str], Counter[str]]


def examine(base: Path, split: str, *, pilot: bool = False) -> Totals:
    """Give the true rows to a separate executable producing integer diagnostics."""
    certificates(base, split, pilot=pilot)
    target = (CHECKS / "pilot" if pilot else CHECKS) / f"{split}.truth.tsv"
    totals: Totals = defaultdict(Counter)
    with ExitStack() as stack:
        files = streams(stack, base, split)
        rows = csv.DictReader(
            stack.enter_context(target.open(encoding="utf-8")), delimiter="\t"
        )
        scorer = stack.enter_context(Reader(base, "support"))
        source = zip(rows, articles(split, pilot=pilot), strict=True)
        for i, (row, (paragraph, short)) in enumerate(source):
            if int(row["ordinal"]) != i:
                raise ValueError("Different article order")
            prior = trial(files, i, 0)
            if not paragraph or not short:
                continue
            report = scorer.ask(" ".join(paragraph), " ".join(short))
            if report.proposals:
                raise ValueError("The diagnostic cannot write descriptions")
            panels = tuple(groups(row, short))
            for rule, case in records(report.details):
                check(i, rule, case, short, prior)
                counts = case.result()
                for panel in panels:
                    totals[(panel, rule)].update(counts)
            if i and i % 10000 == 0:
                print(i, "checked", flush=True)
        if any(f.readline() for f in files.values()):
            raise ValueError("Extra replies")
    return totals


def write(path: Path, totals: Totals) -> None:
    """Check the partition of known possibilities and write the aggregate counts."""
    with path.open("w", encoding="utf-8", newline="") as f:
        columns = list(next(iter(totals.values())))
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(["group", "pool", *columns])
        for (panel, rule), counts in sorted(totals.items()):
            if (
                counts["whole"] + counts["fallback_hit"]
                != counts["elected"] + counts["tied_miss"] + counts["outvoted"]
            ):
                raise ValueError("Missing support")
            if (
                not counts["whole"]
                <= counts["joint_chain"]
                <= counts["joint"]
                <= counts["both"]
            ):
                raise ValueError("Inconsistent support")
            writer.writerow([panel, rule, *(counts[k] for k in columns)])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", choices=("dev", "test"), default="dev")
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("Rehearsal is for development only")
    main = root(pilot=args.pilot)
    overall = examine(main, args.split, pilot=args.pilot)
    write(main / "support" / f"{args.split}.support.tsv", overall)
    for method in POOLS:
        print(method, overall[("pairs", method)])
