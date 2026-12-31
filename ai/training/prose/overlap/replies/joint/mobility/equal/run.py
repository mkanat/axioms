"""Give two candidates the same number of sites at which a Mass could move."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path
from struct import Struct
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.prose.overlap.collections.report import ACROSS
from ai.training.prose.overlap.pairs.prepare import SIX
from ai.training.prose.overlap.replies.joint.mobility.report import (
    CROSSINGS,
    signed,
    trials,
)
from ai.training.prose.overlap.replies.joint.run import sources
from ai.training.prose.overlap.run import compile_scan

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.prose.overlap.replies.joint.mobility.report import Trial


META = Struct("<13I")
RECORD = Struct("<6I")
CODE = Path("replies/joint/mobility/equal")


def strict(base: Path, split: str) -> Iterator[tuple[Trial, int]]:
    """Repeat the earlier strict comparison and number the shared observations."""
    original = [
        (
            memoryview((path / "emitted.cells").read_bytes()).cast("H"),
            memoryview((path / (source.fallback + ".cells")).read_bytes()).cast("H"),
        )
        for source, path in sources(base, split)
    ]
    for trial in trials(base / "overlap" / "replies" / "joint" / split):
        if not trial.a & ACROSS.first or (trial.a ^ trial.b) & ACROSS.first:
            continue
        q = trial.question
        a, b = (signed(table, q.index) for table in original[q.method])
        if a == b:
            yield trial, sum(1 << i for i, m in enumerate(CROSSINGS) if trial.a & m)


def directory(base: Path, split: str) -> Path:
    """Locate one fixed-pair experiment separately from the untrimmed one."""
    return base / "overlap" / CODE / split


def run(root: Path, split: str) -> None:
    """Write the competing Masses and measure all requested positions in one pass."""
    base = root / "prose"
    dest = directory(base, split)
    dest.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=dest.parent) as temp:
        stage = Path(temp)
        (stage / CODE).mkdir(parents=True)
        names = [source.name for source, _ in sources(base, split)]
        counts = [0] * len(names)
        with (
            (stage / "words").open("wb") as rows,
            (stage / "groups").open("wb") as meta,
        ):
            for trial, mask in strict(base, split):
                rows.write(SIX.pack(*trial.issued))
                rows.write(SIX.pack(*trial.rival))
                meta.write(META.pack(*trial.question, mask))
                counts[trial.question.method] += 1
        print("writer strict", flush=True)
        for name, count in zip(names, counts, strict=True):
            print(name, count, flush=True)
        subprocess.run(
            [
                compile_scan(str(CODE / "observe"), stage),
                root / "links" / "index" / "text",
                stage / "words",
                stage / "sites",
            ],
            check=True,
        )
        for name in ("groups", "words", "sites"):
            (stage / name).replace(dest / name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    args = parser.parse_args()
    run(ROOT, args.split)
