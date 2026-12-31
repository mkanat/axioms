"""Hash replay inputs and issued decisions separately from all reference scoring."""

from __future__ import annotations

import argparse
import hashlib
from typing import TYPE_CHECKING

from ai.training.descriptions.meaning.cycle.choose import directory
from ai.training.descriptions.meaning.intervals.choose import POLICIES
from ai.training.descriptions.meaning.intervals.learn import folder
from ai.training.descriptions.meaning.prepare import DATA, WORK
from ai.training.descriptions.meaning.write.effects import records
from ai.training.descriptions.meaning.write.input import output, source
from ai.training.descriptions.meaning.write.publish import Selection

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

PROGRAMS = {
    "answers": (21, 5),
    "cross": (13, 1),
    "compose": (11, 0),
    "admit": (16, 1),
}


def selected() -> int:
    """Read the single choice of setting made on blank development coverage."""
    (row,) = records(output(pilot=False) / "selection.tsv")
    decision = Selection(int(row["paired"]), int(row["changed"]))
    if decision.ratio != int(row["ratio"]):
        raise ValueError("Inconsistent selection")
    return decision.ratio


def files(path: Path) -> Iterator[Path]:
    """Every program must have all output and evidence files, including controls."""
    answers = list(path.glob("*.tsv"))
    traces = list(path.glob("*.trace"))
    if (len(answers), len(traces)) != PROGRAMS[path.name]:
        raise ValueError(f"Unexpected output count in {path}")
    yield from answers
    yield from traces


def manifest(split: str, part: str) -> Iterator[Path]:
    """Locate only the documents that should be available at the time of issue."""
    writer = output(pilot=False)
    intervals = folder(pilot=False)
    if split == "train":
        if part != "training":
            raise ValueError("Use training for the train split")
        bank = source(pilot=False)
        yield from (bank / key for key in ("history.tsv", "usage.tsv"))
        yield from (writer / key for key in ("entries", "examples", "selection.tsv"))
        yield from (intervals / key for key in ("roles.tsv", "sites.tsv"))
        return
    if part == "intervals":
        yield from (intervals / split / (key + ".tsv") for key in (*POLICIES, "other"))
        return
    if part not in {"prefix", "blank"}:
        raise ValueError(part)
    setting = selected()
    name = split + "." + part
    yield DATA / "checks" / (name + ".tsv")
    for k in ("meaning", "meaning_raw"):
        yield WORK / f"{split}.{k}.{part}.tsv"
    for ratio in (32, 128):
        where = writer / name / str(ratio)
        yield where / "coverage.tsv"
        yield from files(where / "answers")
        yield from files(where / "cross")
        if part == "blank":
            yield from files(where / "compose")
            if ratio == setting:
                yield from files(where / "admit")
                yield directory(where) / "choices.tsv"


def main() -> None:
    """Print a standalone sha256sum list in sorted repository-relative order."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("train", "dev", "test"))
    parser.add_argument("part", choices=("training", "blank", "prefix", "intervals"))
    args = parser.parse_args()
    for file in sorted(manifest(args.split, args.part)):
        with file.open("rb") as f:
            digest = hashlib.file_digest(f, "sha256")
        print(digest.hexdigest(), str(file), sep="  ")


if __name__ == "__main__":
    main()
