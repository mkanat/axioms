"""Publish aggregate evidence separately from source text, requests and prediction ledgers."""

from __future__ import annotations

import argparse
from hashlib import file_digest
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.revisions.movement.data import COHORTS
from ai.training.revisions.movement.run import Experiment

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

BOTH = ("summary", "compared", "robust", "families", "outcomes", "audit")
LEADS = ("moves", "neighbors", "lexical", "scope", "travel")
PANEL = ("readers", "paired", "agreement")
PAGES = ("document_totals", "documents")
PLAIN = frozenset(("outcomes", "audit"))


def generated(split: str) -> Iterator[Path]:
    """Digest raw training evidence or the exact inputs and issued answers."""
    for cohort in COHORTS:
        d = Experiment(cohort).directory
        if split == "train":
            for suffix in ("mov", "whole", "rules", "proof", "sites"):
                yield d / f"train.{suffix}"
            if cohort == "leads":
                yield d / "neighbor.tsv"
            else:
                yield d / "train.turns"
                yield d / "train.anchors"
        else:
            yield d / f"{split}.old"
            yield d / f"{split}.ledger"
            if cohort == "leads":
                for suffix in ("shifts", "letters", "old.widths", "prose.widths"):
                    yield d / f"{split}.{suffix}"
            else:
                yield d / f"{split}.marks"
                yield d / f"{split}.order"


def checksums(split: str) -> None:
    """Print a reproducibility manifest before measuring outcomes."""
    for path in generated(split):
        with path.open("rb") as f:
            print(file_digest(f, "sha256").hexdigest(), str(path), sep="  ")


def combine(name: str, trials: Iterable[Experiment], output: Path) -> None:
    """Require identical column order in each cohort and split."""
    expected = None
    with (output / f"{name}.tsv").open("w", encoding="utf-8") as dest:
        for t in trials:
            source = t.directory / f"{t.split}.{name}.tsv"
            with source.open(encoding="utf-8") as f:
                header = "measure\tcount\n" if name in PLAIN else next(f)
                if not expected:
                    expected = header
                    dest.write("split\tcohort\t" + header)
                if header != expected:
                    raise ValueError(f"Different headings for {source}")
                for line in f:
                    if line.count("\t") != expected.count("\t"):
                        raise ValueError(f"Different fields for {source}")
                    dest.write(f"{t.split}\t{t.cohort}\t{line}")


def observations(splits: tuple[str, ...], output: Path) -> None:
    """Retain the scan totals for both whole and local changes."""
    names = None
    with (output / "observations.tsv").open("w", encoding="ascii") as out:
        for split in ("train", *splits):
            for cohort in COHORTS:
                folder = Experiment(cohort).directory
                counts = dict(
                    x.split()
                    for x in (folder / f"{split}.counts")
                    .read_text(encoding="ascii")
                    .splitlines()
                )
                with (folder / f"{split}.whole").open("rb") as f:
                    counts["whole"] = str(sum(1 for _ in f))
                if names is None:
                    names = tuple(counts)
                    print("split", "cohort", *names, sep="\t", file=out)
                if tuple(counts) != names:
                    raise ValueError("Changed observer schema")
                print(split, cohort, *counts.values(), sep="\t", file=out)


def verify(t: Experiment) -> None:
    """Require the control and novelty summaries to agree with the main counts."""

    def table(name: str, fields: int) -> dict[tuple[str, ...], list[int]]:
        with (t.directory / f"{t.split}.{name}.tsv").open(encoding="ascii") as f:
            next(f)
            items = [s.split() for s in f]
        return {tuple(row[:fields]): list(map(int, row[fields:])) for row in items}

    reference = table("summary", 3)
    controls = table("robust", 2)
    for name, policy, gate in (
        ("all", "all", "any"),
        ("majority", "all", "majority"),
        ("whole", "whole", "any"),
    ):
        main = reference[(gate, policy, "issued")]
        if main != controls[(name, "issued")]:
            raise ValueError("Changed policy counts")
        if main[0] != main[2] + main[3] - main[4] + main[5]:
            raise ValueError("Inconsistent movement totals")
        if (
            t.split == "test"
            and policy == "all"
            and main != table("novel", 2)[(gate, "all")]
        ):
            raise ValueError("Changed novelty counts")


def collect(output: Path, *, test: bool, panel: bool) -> None:
    """Merge small tables. Omit all hidden data until the explicit final run."""
    output.mkdir(parents=True, exist_ok=True)
    splits = ("dev", "test") if test else ("dev",)
    trials = [Experiment(c, s) for s in splits for c in COHORTS]
    for t in trials:
        verify(t)
    observations(splits, output)
    for name in BOTH:
        combine(name, trials, output)
    for name in LEADS:
        combine(name, (t for t in trials if t.cohort == "leads"), output)
    for name in PAGES:
        combine(name, (t for t in trials if t.cohort == "pairs"), output)
    if test:
        combine("novel", (t for t in trials if t.split == "test"), output)
    raw = trials[0].directory.parent
    (output / "scale.tsv").write_bytes((raw / "scale.tsv").read_bytes())
    if panel:
        for name in PANEL:
            (output / f"{name}.tsv").write_bytes(
                (raw / f"test.{name}.tsv").read_bytes()
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("hash", "tables"))
    parser.add_argument("--split", choices=("dev", "train", "test"), default="dev")
    parser.add_argument("--panel", action="store_true")
    parser.add_argument("--output", type=Path)
    a = parser.parse_args()
    if a.action == "hash":
        checksums(a.split)
    elif a.output is None or a.split == "train" or (a.panel and a.split != "test"):
        parser.error(
            "Supply --output and --split dev or test for tables. Panels are test only."
        )
    else:
        collect(a.output, test=a.split == "test", panel=a.panel)
