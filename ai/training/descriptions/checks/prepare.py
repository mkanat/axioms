"""Build and check a case-folded index on publisher descriptions only."""

from __future__ import annotations

import argparse
import subprocess
from itertools import islice
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.completion.build_large import prepare
from ai.training.corpus.links.index import build
from ai.training.descriptions.checks.requests import (
    DATA,
    PILOT_TRAIN,
    WORK,
    file_digest,
)
from ai.training.prose.live.names import lookup

HERE = Path(__file__).parent


def addresses(index: Path, folder: Path) -> None:
    """Give the reader an exact map from spellings to IDs with no Python vocabulary."""
    length = (index / "counts").stat().st_size // 4 - 1
    lookup(index / "words", folder, size=length)


def build_index(text: Path, index: Path, *, rank: bool = True) -> None:
    """Use the tested prose builder and verify every position and every label."""
    if index.exists():
        raise FileExistsError(f"Index already exists in {index}")
    index.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=index.parent) as folder:
        root = Path(folder)
        stage = root / "index"
        prepare(text, stage)
        source, expected = build.fingerprint(text)
        build.decode(build.compile_helper("decode", root), stage, expected)
        build.sort(
            build.compile_helper("order", root),
            stage,
            root,
            stage / "positions",
            batch=8_000_000,
        )
        build.verify(
            build.compile_helper("verify", root),
            stage,
            root,
            stage / "positions",
            window=8_000_000,
        )
        if rank:
            binary = root / "count"
            subprocess.run(
                [
                    "g++",
                    "-std=c++20",
                    "-O3",
                    "-Wall",
                    "-Wextra",
                    "-Werror",
                    HERE / "count.cpp",
                    "-o",
                    binary,
                ],
                check=True,
            )
            subprocess.run([binary, stage, stage / "rank"], check=True)
        addresses(stage, stage)
        (stage / "source").write_text(source + "\n", encoding="ascii")
        stage.rename(index)


def sample(source: Path, target: Path) -> None:
    """Use the first complete pages as a small rehearsal source."""
    with source.open("rb") as rows, target.open("wb") as out:
        out.writelines(islice(rows, PILOT_TRAIN))


def ensure(source: Path, index: Path, *, rank: bool = True) -> None:
    """Reuse only a validated matching cache."""
    if not index.exists():
        build_index(source, index, rank=rank)
    if file_digest(source) != (index / "source").read_text(encoding="ascii").strip():
        raise ValueError(
            f"The cached index is for a different training source than {source}"
        )


def main(*, pilot: bool) -> None:
    """Keep the all-paragraph search separate from the pilot."""
    if pilot:
        base = WORK / "pilot"
        base.mkdir(parents=True, exist_ok=True)
        sample(DATA / "train.clean.txt", base / "train.clean.txt")
        sample(DATA / "train.first.txt", base / "train.first.txt")
        ensure(base / "train.clean.txt", base / "index")
        ensure(base / "train.first.txt", base / "prose", rank=False)
    else:
        ensure(DATA / "train.clean.txt", WORK / "index")
        addresses(DATA.parent / "links" / "index", WORK)
    print("Ready")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    main(pilot=parser.parse_args().pilot)
