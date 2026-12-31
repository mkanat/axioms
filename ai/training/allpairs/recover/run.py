"""Reproduce the positive-key certificate at each level and check every indexed row."""

from __future__ import annotations

import argparse
import hashlib
import subprocess
from array import array
from pathlib import Path

from ai.training.completion.index import ROOT, Index

HERE = Path(__file__).parent
SCRATCH = ROOT / "allpairs/recover"
CORPORA = ("brown", "books", "wiki", "tatoeba")


def build(exe: Path, *, program: str = "peel.cpp") -> None:
    """Build outside the source tree."""
    exe.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "g++",
            "-std=c++20",
            "-O3",
            "-Wall",
            "-Wextra",
            "-pedantic",
            str(HERE / program),
            "-o",
            str(exe),
        ],
        check=True,
    )


def confirm(folder: Path) -> str:
    """Check the integer table by re-encoding all prepared rows independently."""
    index = Index(folder / "index")
    if len(index.ids) != len(index.words) or tuple(index.text[:2]) != (0, 0):
        raise ValueError("Bad alphabet or row separator")
    start = 2
    data = folder / "train.txt"
    with data.open(encoding="utf-8") as stream:
        for i, line in enumerate(stream):
            words = array("I", map(index.ids.__getitem__, line.casefold().split()))
            if not words:
                raise ValueError(f"Empty row at {i}")
            stop = start + len(words)
            if (
                index.starts[i] != start
                or index.text[start:stop] != words
                or index.text[stop]
                or index.starts[i + 1] != stop + 1
            ):
                raise ValueError(f"Row mismatch at {i}")
            start = stop + 1
    if start != len(index.text) or start != index.starts[-1]:
        raise ValueError("Extra text at end")
    result = []
    for path in (data, folder / "index/text"):
        with path.open("rb") as src:
            result.append(f"{hashlib.file_digest(src, 'sha256').hexdigest()}  {path}\n")
    return "".join(result)


def run(corpora: list[str]) -> None:
    """Return one table and one input record per corpus."""
    exe = SCRATCH / "peel"
    build(exe)
    for corpus in corpora:
        folder = ROOT / corpus
        hashes = confirm(folder)
        result = subprocess.run(
            [str(exe), str(folder / "index/text")],
            check=True,
            text=True,
            capture_output=True,
        )
        for suffix, text in [("tsv", result.stdout), ("sha256", hashes)]:
            path = HERE / f"{corpus}.{suffix}"
            if path.exists() and path.read_text(encoding="utf-8") != text:
                raise ValueError(f"Inputs or output changed for {path}")
            path.write_text(text, encoding="utf-8")
        print(corpus, result.stdout, sep="\n", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus", choices=CORPORA)
    args = parser.parse_args()
    run([args.corpus] if args.corpus else list(CORPORA))
