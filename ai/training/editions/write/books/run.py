"""Change only which earlier observations supplied the training origins."""

from __future__ import annotations

import argparse
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.editions.write.books.split import (
    DATA,
    HERE,
    HOLDOUT,
    JOINT,
    SCHEMES,
    prepare,
)
from ai.training.editions.write.run import Direction, directions

if TYPE_CHECKING:
    from collections.abc import Iterator


def comparisons() -> Iterator[str]:
    """Give a stable name to every output of a single training run."""
    yield from JOINT
    for scheme in SCHEMES:
        for which in ("same", "other"):
            for n in (1, 2):
                yield f"{scheme}-{which}{n}"
    for which in HOLDOUT:
        for n in (1, 2):
            yield f"{which}{n}"


ARMS = tuple(comparisons())


def selected(sample: str) -> list[Direction]:
    """Use one pair for a development check and all pairs in the test."""
    if sample == "dev":
        return [Direction("asv", "bbe")]
    return list(directions(None, None, 1, words_only=False))


def compile_program(data: Path = DATA) -> Path:
    """Build the training divisions and retain the original vote implementation."""
    data.mkdir(parents=True, exist_ok=True)
    target = data / "rebind"
    with TemporaryDirectory(dir=data) as tmp:
        local = Path(tmp) / target.name
        subprocess.run(
            [
                "g++",
                "-std=c++20",
                "-Wall",
                "-Wextra",
                "-Werror",
                "-O3",
                HERE / "rebind.cpp",
                "-o",
                local,
            ],
            check=True,
        )
        local.replace(target)
    return target


def manifest(folder: Path) -> dict[str, tuple[int, int, int]]:
    """Report changed verse divisions, eligible votes and the number of requests."""
    counts = {}
    for line in (folder / "manifest.tsv").read_text(encoding="utf-8").splitlines():
        arm, different, sites, total = line.split()
        counts[arm] = int(different), int(sites), int(total)
    if tuple(counts) != ARMS:
        raise ValueError("Incomplete set of training comparisons")
    return counts


def examine(d: Direction, sample: str, exe: Path, groups: Path) -> str:
    """Write predictions from the same source and given openings as before."""
    path = DATA / f"{sample}.{d.name}"
    path.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=DATA) as tmp:
        stage = Path(tmp)
        with (stage / "manifest.tsv").open("w", encoding="utf-8") as log:
            subprocess.run(
                [
                    exe,
                    d.folder / "train",
                    groups,
                    d.folder / f"{sample}.requests",
                    stage,
                    "all",
                ],
                stdout=log,
                check=True,
            )
        manifest(stage)
        for item in stage.iterdir():
            item.replace(path / item.name)
    return d.name


def run(sample: str, workers: int) -> None:
    """Keep separate writers for every direction even when run concurrently."""
    exe = compile_program()
    groups = prepare()
    jobs = selected(sample)
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = [pool.submit(examine, d, sample, exe, groups) for d in jobs]
        for f in futures:
            print(sample, f.result(), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("--workers", type=int, default=1)
    options = parser.parse_args()
    run(options.split, options.workers)
