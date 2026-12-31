"""Run every blank opening on the same nested training subsets."""

from __future__ import annotations

import argparse
import csv
import subprocess
from collections import defaultdict
from contextlib import ExitStack
from itertools import islice
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.descriptions.write.encode import DATA, encode, pair_rows, root
from ai.training.descriptions.write.run import CHECKS, command, issue
from ai.training.descriptions.write.score import (
    Answer,
    Figures,
    answer,
    articles,
    measure,
    verify,
    write,
)

if TYPE_CHECKING:
    from typing import TextIO

STEPS = (100, 10, 1)
REMAINDER = 3


def work(base: Path, step: int) -> Path:
    """Code the full observation study as the last point in this series."""
    return base / "scale" / str(step) if step > 1 else base


def index(base: Path, step: int) -> None:
    """Retain every step-th article, including the corresponding blank rows."""
    if step <= REMAINDER:
        raise ValueError("Use the full index directly")
    folder = work(base, step)
    folder.mkdir(exist_ok=True, parents=True)
    with (
        (DATA / "train.first.txt").open(encoding="utf-8") as a,
        (DATA / "train.clean.txt").open(encoding="utf-8") as b,
        TemporaryDirectory(dir=folder) as tmp,
    ):
        dest = Path(tmp) / "index"
        dest.mkdir()
        encode(
            dest,
            pair_rows(
                islice(a, REMAINDER, None, step), islice(b, REMAINDER, None, step), None
            ),
        )
        subprocess.run([command("sites", base), dest], check=True)
        dest.replace(folder / "index")


def generate(base: Path, step: int, split: str) -> None:
    """Apply the identical writers to all supplied paragraphs at one scale."""
    folder = work(base, step)
    issue(folder, CHECKS / f"{split}.blank.tsv", folder, split, "blank")


def compare(base: Path, split: str) -> None:
    """Compare the same pages against each immediately smaller training sample."""
    path = base / "scale" / f"{split}.scores.tsv"
    table: dict[tuple[str, int], Figures] = defaultdict(Figures)
    for step in STEPS:
        folder = work(base, step)
        if step != 1:
            detail = measure(folder, split, "blank")
            write(folder / f"{split}.blank.scores.tsv", detail)
        verify(folder / f"{split}.blank.sha256")
    with ExitStack() as entered:
        files: dict[tuple[str, int], TextIO] = {}
        for f in sorted(work(base, 100).glob(f"{split}.*.blank.tsv")):
            rule = f.name.split(".")[1]
            for step in STEPS:
                files[(rule, step)] = entered.enter_context(
                    (work(base, step) / f.name).open(encoding="utf-8")
                )
        for i, (paragraph, short) in enumerate(articles(split)):
            actual = Answer("end", short)
            prior: dict[str, Answer] = {}
            for (rule, step), stream in files.items():
                response = answer(next(stream), i, 0)
                if paragraph and short:
                    table[(rule, step)].add(
                        i, actual, response, prior.get(rule, response)
                    )
                prior[rule] = response
        if any(f.readline() for f in files.values()):
            raise ValueError("Extra answers")
    with path.open("w", encoding="utf-8", newline="") as output:
        tab = csv.writer(output, delimiter="\t", lineterminator="\n")
        tab.writerow(["rule", "step", *Figures().record()])
        for (rule, step), row in table.items():
            tab.writerow([rule, step, *row.record().values()])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("index", "blank", "compare"))
    parser.add_argument("--split", choices=("dev", "test"), default="dev")
    parser.add_argument("--step", type=int, choices=STEPS[:-1])
    args = parser.parse_args()
    directory = root(pilot=False)
    if args.mode == "compare":
        compare(directory, args.split)
    elif args.step is None:
        parser.error("Supply --step 100 or --step 10")
    elif args.mode == "index":
        index(directory, args.step)
    else:
        generate(directory, args.step, args.split)
