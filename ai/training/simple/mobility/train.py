"""Induce possible exchanges from paired English rows without seeing held-out text."""

from __future__ import annotations

import argparse
import hashlib
import subprocess
import sys
from array import array
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

HOME = Path("tmp/symbols/simple")
OUT = HOME / "mobility"
SOURCE = Path(__file__).resolve().parent
METHODS = ("paired", "swapped", "skip1", "skip3", "direct")
LINKS = (
    "mutual",
    "strict",
    "hidden",
    "matched",
    "matched-strict",
    "matched-hidden",
    "wrong",
)


def token_rows(source: Path) -> Iterator[tuple[str, ...]]:
    """Keep case-folded complete tokens and retain the position of a blank line."""
    with source.open(encoding="utf-8") as f:
        for raw in f:
            s = raw.removesuffix("\n").casefold()
            if not s:
                yield ()
                continue
            fields = tuple(s.split(" "))
            if any(not t or "\t" in t for t in fields):
                raise ValueError(f"Invalid Masses in {source}")
            yield fields


def assignments(source: Path, kind: str) -> list[int]:
    """Use a recovered counterpart or the same ordinary page with its true counterpart."""
    if kind not in LINKS:
        raise ValueError("Unknown pairing procedure")
    path = (
        source
        / "align"
        / ("train.hidden.pairs.tsv" if kind.endswith("hidden") else "train.pairs.tsv")
    )
    result = []
    used: set[int] = set()
    with path.open(encoding="utf-8") as f:
        for i, row in enumerate(f):
            en, b, choices, mutual, strict = map(int, row.split("\t"))
            if i != en or strict > mutual or (mutual and (choices != 1 or b < 0)):
                raise ValueError("Invalid recovered pairing")
            if strict if kind.endswith("strict") else mutual:
                if b in used:
                    raise ValueError("Reciprocal pairing is not one to one")
                used.add(b)
                result.append(i if kind.startswith("matched") else b)
            else:
                result.append(-1)
    if len(result) <= max(used, default=-1):
        raise ValueError("Out-of-range pairing")
    if kind == "wrong":
        # Rotate the recovered Simple pages, retaining the exact row pool.
        order = sorted(
            (i for i, b in enumerate(result) if b >= 0),
            key=lambda i: hashlib.sha256(str(i).encode()).digest(),
        )
        for i, b in zip(order, [result[j] for j in order[1:] + order[:1]], strict=True):
            result[i] = b
    return result


type Row = tuple[str, ...]
type Paired = tuple[Row, Row]


def paired(source: Path, kind: str) -> Iterator[Paired]:
    """Read only training rows. A rejected pair becomes blank on both sides."""
    a = token_rows(source / "train.en.txt")
    b = token_rows(source / "train.simple.txt")
    if kind == "paired":
        yield from zip(a, b, strict=True)
        return
    alignments = assignments(source, kind)
    pool = list(b)
    if len(alignments) != len(pool):
        raise ValueError("Missing recovered alignments")
    for row, j in zip(a, alignments, strict=True):
        yield (row, pool[j]) if j >= 0 else ((), ())


def encode(rows: Iterable[Paired], out: Path) -> None:
    """Encode Masses in first appearance order. Zero closes a row and 1, 2 are boundaries."""
    if sys.byteorder != "little" or array("I").itemsize != 4:
        raise ValueError("Use four-byte little-endian integers")
    out.mkdir(exist_ok=True, parents=True)
    labels: dict[str, int] = {}
    n = 0
    with TemporaryDirectory(dir=out) as tmp:
        folder = Path(tmp)
        with (folder / "rows").open("wb") as data:
            for pair in rows:
                n += bool(pair[0] and pair[1])
                for side in pair:
                    ids = array(
                        "I", (labels.setdefault(t, len(labels) + 3) for t in side)
                    )
                    ids.append(0)
                    data.write(ids.tobytes())
        with (folder / "words").open("w", encoding="utf-8") as f:
            for t in labels:
                print(int(t.isalpha()), t, sep="\t", file=f)
        for key in ("rows", "words"):
            (folder / key).replace(out / key)
    print(f"{n} nonempty training pairs", flush=True)


def compiler(destination: Path) -> Path:
    """Compile once for the selected comparisons."""
    program = destination / "learn"
    destination.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=destination) as tmp:
        path = Path(tmp) / "learner"
        subprocess.run(
            [
                "g++",
                "-O3",
                "-std=c++20",
                "-Wall",
                "-Wextra",
                "-Werror",
                SOURCE / "learn.cpp",
                "-o",
                path,
            ],
            check=True,
        )
        path.replace(program)
    return program


def freeze(method: Path, files: list[Path]) -> None:
    """Hash the ledgers before reading any evaluation data."""
    with (method / "written.sha256").open("w", encoding="utf-8") as f:
        for p in sorted(files):
            with p.open("rb") as source:
                digest = hashlib.file_digest(source, "sha256").hexdigest()
            print(f"{digest}  {p}", file=f)


def discover(program: Path, data: Path, out: Path, method: str) -> None:
    """Record both worked placements and the compact first-discovery dictionary."""
    out.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=out) as tmp:
        folder = Path(tmp)
        summary = subprocess.check_output([program, data, folder, method], text=True)
        print(out, summary, sep="\n", end="", flush=True)
        (folder / "summary.txt").write_text(summary, encoding="utf-8")
        written = [p.replace(out / p.name) for p in sorted(folder.iterdir())]
        freeze(out, written)


def main() -> None:
    """Generate from training with no dictionary or held-out inputs."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--method", action="append", choices=METHODS)
    parser.add_argument("--pairs", choices=("paired", *LINKS), default="paired")
    parser.add_argument(
        "--reuse", action="store_true", help="reuse the existing numeric input"
    )
    args = parser.parse_args()
    dest = OUT if args.pairs == "paired" else OUT / args.pairs
    if not args.reuse:
        encode(paired(HOME, args.pairs), dest)
    program = compiler(dest)
    for method in args.method or ["paired"]:
        discover(program, dest, dest if method == "paired" else dest / method, method)


if __name__ == "__main__":
    main()
