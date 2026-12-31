"""Give the expanded search only positions, spelling numbers and a query mask."""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from array import array
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.simple.align.open.cache import STUDY
from ai.training.simple.align.prepare import DATA, PARTS, WORK, order

TRIALS = PARTS[1:]
PROJECTIONS = ("visible", "hidden")
CONDITIONS = ("paired", "fixed_base", "fixed", "scaled_base", "scaled", "dropout")
FILES = (
    "queries",
    *(f"{m}.{p}" for m in PROJECTIONS for p in (*CONDITIONS, "origins")),
)


def compile_search(study: Path = STUDY) -> Path:
    """Build a private binary, publishing only on successful compilation."""
    study.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=study) as d:
        binary = Path(d) / "search"
        subprocess.run(
            [
                "g++",
                "-Werror",
                "-Wall",
                "-Wextra",
                "-std=c++20",
                "-O3",
                Path(__file__).with_suffix(".cpp"),
                "-o",
                binary,
            ],
            check=True,
        )
        return binary.replace(study / binary.name)


def counts(folder: Path) -> dict[str, int]:
    """Check the retained position and exposure files against their row totals."""
    result: dict[str, int] = json.loads((folder / "counts.json").read_bytes())
    n = result["added"]
    if (folder / "positions").stat().st_size != 4 * (result["positions"] + n):
        raise ValueError("Incomplete English alternatives")
    if (folder / "exposure").stat().st_size != 32 * n:
        raise ValueError("Incomplete exposure checksums")
    return result


def queries(data: Path, part: str, training: int) -> array[int]:
    """Shuffle training and current flags with the direct Simple permutation."""
    size = training
    for folder in (data, data / "different"):
        with (folder / f"{part}.simple.txt").open("rb") as stream:
            size += sum(1 for _ in stream)
    shuffled = sorted(range(size), key=lambda i: order("simple", i, 0))
    return array("I", (j for j, i in enumerate(shuffled) if i >= training))


def translate(original: Path, extra: Path) -> array[int]:
    """Only spellings in the direct alphabet can agree with a Simple symbol."""
    with original.open("rb") as words:
        ids = {w: i for i, w in enumerate(words, 1)}
    result = array("I", [0])
    with extra.open("rb") as words:
        result.extend(ids.get(w, 0) for w in words)
    return result


def checksums(folder: Path) -> str:
    """Cover all projections, rankings, support tables and blind question indices."""
    hashes = []
    for name in FILES:
        with (folder / name).open("rb") as f:
            digest = hashlib.file_digest(f, "sha256").hexdigest()
        hashes.append(f"{digest}  {name}\n")
    return "".join(hashes)


def verify(folder: Path) -> None:
    """Block scoring on any incomplete or altered decision file."""
    if (folder / "sealed.sha256").read_text(encoding="ascii") != checksums(folder):
        raise ValueError("Changed decisions")


def predict(
    part: str,
    binary: Path,
    work: Path = WORK,
    data: Path = DATA,
    study: Path = STUDY,
) -> None:
    """Write a fresh set of predictions before any access to the pairing keys."""
    if part not in TRIALS:
        raise ValueError(part)
    original = work / part
    cache = study / "cache"
    report = counts(cache)
    destination = study / part
    if destination.exists():
        raise FileExistsError(destination)
    with TemporaryDirectory(dir=study) as temp:
        stage = Path(temp)
        out = stage / "out"
        out.mkdir()
        with (out / "queries").open("wb") as f:
            queries(data, part, report["excluded_paired"]).tofile(f)
        mapping = translate(original / "key" / "words", cache / "words")
        if len(mapping) != 1 + report["spellings"]:
            raise ValueError("Unexpected alphabet length")
        with (stage / "translation").open("wb") as f:
            mapping.tofile(f)
        subprocess.run(
            [
                binary,
                original / "public",
                cache / "positions",
                out / "queries",
                stage / "translation",
                str(report["added"]),
                out,
            ],
            check=True,
        )
        (out / "sealed.sha256").write_text(checksums(out), encoding="ascii")
        destination.mkdir()
        out.replace(destination / "out")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=TRIALS)
    args = parser.parse_args()
    predict(args.part, compile_search())
