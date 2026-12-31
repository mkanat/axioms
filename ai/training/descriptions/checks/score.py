"""Verify complete deliveries and compare every decision to the same baseline."""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.descriptions.checks import inventory, panels, shuffle
from ai.training.descriptions.checks.ledger import read, read_pages, rule
from ai.training.descriptions.checks.measure import Concentration, Totals, compare
from ai.training.descriptions.checks.requests import file_digest, location

if TYPE_CHECKING:
    from collections.abc import Sequence

    from ai.training.descriptions.checks.ledger import Answer

type Row = dict[str, int | str]
type Groups = dict[str, dict[str, int]]


def publish(path: Path, rows: list[Row]) -> None:
    """Write tabular evidence without updating incomplete reports."""
    if not rows:
        return
    with TemporaryDirectory(dir=path.parent) as temp:
        tmp = Path(temp) / "output"
        with tmp.open("w", encoding="utf-8") as f:
            writer = csv.DictWriter(
                f, fieldnames=list(rows[0]), delimiter="\t", lineterminator="\n"
            )
            writer.writeheader()
            writer.writerows(rows)
        tmp.replace(path)


def verify(base: Groups, trial: Groups) -> None:
    """Require exact gains and losses for every published comparison."""
    if base.keys() != trial.keys():
        raise ValueError("Different groups")
    for name, row in trial.items():
        old = base[name]
        for k in ("n", "pages", "scored", "real", "n2", "n3", "n6"):
            if old[k] != row[k]:
                raise ValueError((name, k))
        if row["first"] != old["first"] + row["win1"] - row["lose1"]:
            raise ValueError((name, "first"))
        if row["exact"] != old["exact"] + row["win"] - row["loss"]:
            raise ValueError((name, "exact"))


@dataclass(slots=True)
class Reports:
    """Keep the broad comparison, all panels and matched assignments together."""

    scores: list[Row] = field(default_factory=list)
    groups: list[Row] = field(default_factory=list)
    swaps: list[Row] = field(default_factory=list)
    inputs: list[Row] = field(default_factory=list)

    def publish(self, path: Path) -> None:
        """Store all tables under the same stem."""
        for name in ("scores", "groups", "swaps", "inputs"):
            publish(Path(f"{path}.{name}.tsv"), getattr(self, name))


class Comparison:
    """Run the same panels on each writer and paired reference without target selection."""

    def __init__(
        self, base: Path, folder: Path, split: str, *, partial: bool, pilot: bool
    ) -> None:
        """Load the full set of requests, reference answers and training exposure."""
        self.pages = list(read_pages(split, pilot=pilot))
        self.partial = partial
        self.split = split
        self.before = rule(base, split, partial=partial)
        self.old = list(read(base, self.pages, partial=partial))
        f = folder / f"{split}.truth.tsv"
        self.cases = panels.roster(self.pages, inventory.records(f, self.pages))
        self.tails = (
            list(inventory.suffixes(f.with_suffix(".prefix.tsv"), self.pages))
            if partial
            else []
        )
        self.matches: dict[str, shuffle.Pairs] = (
            {} if partial else shuffle.rotations(self.pages)
        )
        self.report = Reports()
        self.baseline: Groups = {}
        self.include(base, self.old)

    def counts(self, answers: Sequence[Answer]) -> tuple[Groups, Concentration]:
        """Score each cut once with every applicable subset."""
        stats: dict[str, Totals] = defaultdict(Totals)
        forms = Concentration()
        i = 0
        for r in self.cases:
            p = r.page
            for k in p.cuts(partial=self.partial):
                t = compare(p, k, self.old[i], answers[i])
                for key in r.labels:
                    stats[key].add(t)
                if k:
                    for key in panels.cuts(r, k, self.tails[i]):
                        stats[key].add(t)
                if p.paired():
                    forms.add(p, k, answers[i], t)
                i += 1
        if (
            i != len(answers)
            or len(self.old) != i
            or (self.partial and len(self.tails) != i)
        ):
            raise ValueError("Incomplete delivery")
        return {k: v.close() for k, v in stats.items()}, forms

    def include(self, path: Path, answers: Sequence[Answer]) -> None:
        """Register one set of answers or its own baseline."""
        name = rule(path, self.split, partial=self.partial)
        result, forms = self.counts(answers)
        if not self.baseline:
            self.baseline = result
        verify(self.baseline, result)
        if any(x["writer"] == name for x in self.report.scores):
            raise ValueError(("Ambiguous writer", name))
        method = {"writer": name, "base": self.before}
        all_pairs = result["paired"]
        self.report.scores.append({**method, **all_pairs, **forms.report()})
        for key, row in sorted(result.items()):
            self.report.groups.append({**method, "group": key, **row})
        for key, links in sorted(self.matches.items()):
            row = shuffle.results(self.pages, answers, links)
            self.report.swaps.append({"writer": name, "hold": key, **row})
        self.report.inputs.append(
            {"writer": name, "sha256": file_digest(path), "rows": len(answers)}
        )
        print(
            name,
            all_pairs["n"],
            "questions,",
            all_pairs["first"],
            "next,",
            all_pairs["exact"],
            "through End",
            flush=True,
        )

    def process(self, files: Sequence[Path]) -> None:
        """Read one new ledger at a time."""
        for path in files:
            self.include(path, list(read(path, self.pages, partial=self.partial)))


def run(
    split: str,
    files: Sequence[Path],
    *,
    pilot: bool,
    partial: bool,
    batch: str,
) -> None:
    """Save a concise reproduction of every input and decision count."""
    base = files[0]
    folder = location(split, pilot=pilot)
    prefix = f"{split}.{'prefix' if partial else 'blank'}"
    if batch:
        if not batch.isidentifier():
            raise ValueError("Use one identifier for the batch")
        prefix += f".{batch}"
    study = Comparison(base, folder, split, partial=partial, pilot=pilot)
    study.process([p for p in files if p != base])
    study.report.publish(folder / prefix)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument(
        "files",
        nargs="+",
        help="The first ledger supplies the paired comparison",
        type=Path,
    )
    parser.add_argument("--prefix", action="store_true")
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--batch", default="")
    args = parser.parse_args()
    run(
        args.split,
        args.files,
        pilot=args.pilot,
        partial=args.prefix,
        batch=args.batch,
    )
