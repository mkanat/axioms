"""Publish compact aggregate checks and keep all per-article predictions local."""

from __future__ import annotations

import argparse
import csv
import shutil
from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.mobility.corroborate import HERE
from ai.training.simple.mobility.positions import FILES, addresses
from ai.training.simple.mobility.prefer import PREFER
from ai.training.simple.mobility.train import OUT, SOURCE
from ai.training.simple.mobility.words import DEST

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

RECORDS = SOURCE / "results"
CORE = {
    "joint",
    "all",
    "near",
    "left",
    "right",
    "back",
    "through-1",
    "through-2",
    "initial-strict",
    "final-strict",
}
MAIN = (
    "opportunities",
    "ranks",
    "rivals",
    "changes",
    "policy",
    "concentration",
    "coverage",
)
type Row = tuple[str, ...]


class Data(NamedTuple):
    """Select one saved file and its experiment label."""

    name: str
    folder: str
    filename: str


EXTRA = (
    Data("local", ".local", "scores.tsv"),
    Data("local-coverage", ".local", "coverage.tsv"),
    Data("complete", ".local", "complete.tsv"),
    Data("coupled", ".touching", "scores.tsv"),
)


def keep(name: str, row: Row) -> bool:
    """Retain every primary comparison and a fixed set of sensitivity summaries."""
    a, b = row[:2]
    if name == "ranks":
        return (
            a == "all"
            or b == "joint"
            or (
                a in {"new-edges", "aligned", "disjoint", "fixed-1", "fixed-2"}
                and b
                in {"back", "near", "left", "right", "balance", "drop", "among-changes"}
            )
        )
    if name == "rivals":
        return a == "all" or b in {
            "joint-dropped",
            "joint-total",
            "back-dropped",
            "near-dropped",
        }
    return keep_editor(name, row)


def keep_editor(name: str, row: Row) -> bool:
    """Keep broad and selective editor checks without all diagnostic combinations."""
    a, b = row[:2]
    if name in {"coverage", "policy"}:
        return a in CORE - {"joint"}
    if name == "concentration":
        return a in {"joint", "through-1", "final-strict", "initial-strict"}
    if name == "local":
        return a == "local" or b in {"all", "outside-top", "new-edges", "later"}
    if name == "local-coverage":
        return a in {"joint", "local-first", "local-reciprocal"}
    if name == "coupled":
        scope, rival = row[2:4]
        return scope == "all" or (
            rival == "x-only"
            and (b == "chosen" or scope in {"never-in-simple", "never-paired"})
        )
    return True


def paths(splits: list[str]) -> Iterator[tuple[str, str, Path]]:
    """Use only the explicitly requested split names."""
    for split in splits:
        for different in (False, True):
            _, path = addresses(split, different=different)
            yield "different" if different else "same", split, path


def numbers(path: Path) -> Iterator[Row]:
    """Preserve all field values verbatim."""
    with path.open(encoding="utf-8") as f:
        for raw in f:
            yield tuple(raw.rstrip("\n").split("\t"))


def table(spec: Data, splits: list[str]) -> None:
    """Stack title cohorts with their own labels and the original headers."""
    heading = ()
    with (RECORDS / f"{spec.name}.tsv").open("w", encoding="utf-8") as out:
        for cohort, split, path in paths(splits):
            rows = numbers(path.with_suffix(spec.folder) / spec.filename)
            title = next(rows)
            if not heading:
                heading = title
                print("titles", "split", *title, sep="\t", file=out)
            if heading != title:
                raise ValueError("Inconsistent table schemas")
            for row in rows:
                if keep(spec.name, row):
                    print(cohort, split, *row, sep="\t", file=out)


def sum_articles(path: Path) -> Iterator[Row]:
    """Distinguish several simultaneous changes from a single top action."""
    counts: dict[str, Counter[str]] = {"one": Counter(), "multiple": Counter()}
    with path.open(encoding="utf-8") as f:
        for item in csv.DictReader(f, delimiter="\t"):
            scope = "one" if int(item["edits"]) == 1 else "multiple"
            counts[scope]["pages"] += 1
            counts[scope].update({k: int(v) for k, v in item.items() if k != "page"})
    columns = (
        "pages",
        "edits",
        "y",
        "x",
        "y_near",
        "x_near",
        "all_y",
        "all_near",
        "full_y",
        "full_x",
    )
    yield ("scope", *columns)
    for name, records in counts.items():
        yield (name, *(str(records[c]) for c in columns))


def auxiliary(splits: list[str]) -> None:
    """Retain acceptance, simultaneous writing, and alternative-choice denominators."""
    with (RECORDS / "eligibility.tsv").open("w", encoding="utf-8") as out:
        print("titles", "split", "stage", "group", "count", "pages", sep="\t", file=out)
        for cohort, split, path in paths(splits):
            for method, n, pages in numbers(
                path.with_suffix(".actions") / "counts.tsv"
            ):
                print(cohort, split, "action", method, n, pages, sep="\t", file=out)
            for method, n in numbers(path.with_suffix(".scores") / "rival_counts.tsv"):
                print(cohort, split, "alternative", method, n, "-", sep="\t", file=out)
            for method, n in numbers(path.with_suffix(".local") / "counts.tsv"):
                print(cohort, split, "local", method, n, "-", sep="\t", file=out)
    with (RECORDS / "simultaneous.tsv").open("w", encoding="utf-8") as out:
        first = True
        for cohort, split, path in paths(splits):
            rows = sum_articles(path.with_suffix(".scores") / "paragraphs.tsv")
            header = next(rows)
            if first:
                print("titles", "split", *header, sep="\t", file=out)
                first = False
            for row in rows:
                print(cohort, split, *row, sep="\t", file=out)


def training() -> None:
    """Save training comparisons independently of held-out application tables."""
    for path, name in [
        (DEST / "counts.tsv", "words"),
        (DEST / "matched.tsv", "switched"),
        (OUT / "recovery.tsv", "recovery"),
        (PREFER / "comparisons.txt", "positions"),
    ]:
        shutil.copyfile(path, RECORDS / f"{name}.tsv")
    with (RECORDS / "disjoint.tsv").open("w", encoding="utf-8") as f:
        for cohort in ("main", "different"):
            answers = numbers(HERE / "common" / f"{cohort}.tsv")
            cols = next(answers)
            if cohort == "main":
                print("population", *cols, sep="\t", file=f)
            for row in answers:
                if row[0] == "both" or row[3] == "shared":
                    print(cohort, *row, sep="\t", file=f)


def main() -> None:
    """Choose the partitions to publish and whether to include the training evidence."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=FILES, nargs="+")
    parser.add_argument("--training", action="store_true")
    args = parser.parse_args()
    RECORDS.mkdir(exist_ok=True)
    jobs: Iterable[Data] = [Data(name, ".scores", f"{name}.tsv") for name in MAIN]
    for spec in (*jobs, *EXTRA):
        table(spec, args.split)
    auxiliary(args.split)
    if args.training:
        training()


if __name__ == "__main__":
    main()
