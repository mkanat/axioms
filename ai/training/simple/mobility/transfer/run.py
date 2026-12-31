"""Build two separate training indexes and let the writer see a single opening at a time."""

from __future__ import annotations

import argparse
import hashlib
import random
import subprocess
import sys
from array import array
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Iterator

HOME = Path("tmp/symbols/simple")
HERE = Path(__file__).parent
OUT = HOME / "mobility" / "transfer"
EDITIONS = ("en", "simple")
PARTS = ("calibrate", "dev", "reserve", "test")
METHODS = (
    "local",
    "other",
    "literal",
    "first",
    "second",
    "third",
    "any_first",
    "any_second",
    "any_third",
    "gap",
    "gap_backed",
    "outside",
    "swapped",
    "weak",
    "permute",
    "end_only",
    "one_after",
    "two_after",
    "contested",
    "skip",
    "weak_first",
    "late_only",
    "unpaired",
)
PERMUTE = 0x20261231
type Mass = tuple[int, ...]
type Labels = dict[str, int]


class Link(NamedTuple):
    """One exchange with words ordered as English then Simple English."""

    x: Mass
    y: Mass
    level: int
    count: int


def compile_tool(folder: Path, name: str) -> Path:
    """Put each binary next to the files it reads."""
    folder.mkdir(parents=True, exist_ok=True)
    dest = folder / name
    with TemporaryDirectory(dir=folder) as tmp:
        program = Path(tmp) / name
        subprocess.run(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-Wall",
                "-Wextra",
                "-Werror",
                HERE / (name + ".cpp"),
                "-o",
                program,
            ],
            check=True,
        )
        program.replace(dest)
    return dest


def digest(files: list[Path], out: Path) -> None:
    """Record the answers before examining withheld continuations."""
    with out.open("w", encoding="utf-8") as target:
        for f in sorted(files):
            with f.open("rb") as source:
                print(
                    f"{hashlib.file_digest(source, 'sha256').hexdigest()}  {f}",
                    file=target,
                )


def integers(values: Mass) -> bytes:
    """Pack little-endian numeric records."""
    if sys.byteorder != "little" or array("I").itemsize != 4:
        raise ValueError("Use four-byte little-endian unsigned integers")
    return array("I", values).tobytes()


def encode(labels: Labels, path: Path, out: Path) -> tuple[int, int]:
    """Zero delimits paragraphs. Words first seen in the new opening have no prior sites."""
    n = 0
    rows = 0
    with path.open(encoding="utf-8") as stream, out.open("wb") as data:
        data.write(integers((0,)))
        for line in stream:
            words = tuple(
                labels.setdefault(s, len(labels) + 1) for s in line.casefold().split()
            )
            data.write(integers((*words, 0)))
            n += len(words)
            rows += 1
    return rows, n


def encode_training(root: Path, dest: Path) -> Labels:
    """Index both unlabelled collections as independent sets of rows."""
    labels: Labels = {}
    dest.mkdir(exist_ok=True, parents=True)
    for side in EDITIONS:
        rows, n = encode(labels, root / f"train.{side}.txt", dest / f"{side}.text")
        print(side, rows, "articles,", n, "positions", flush=True)
    (dest / "letters").write_bytes(bytes([0]) + bytes(t.isalpha() for t in labels))
    (dest / "words").write_text("\n".join(labels) + "\n", encoding="utf-8")
    return labels


def vocabulary(dest: Path) -> Labels:
    """Open only the training vocabulary."""
    with (dest / "words").open(encoding="utf-8") as f:
        return {line.rstrip("\n"): i for i, line in enumerate(f, 1)}


def links(labels: Labels, path: Path) -> Iterator[Link]:
    """Keep the proposed pairs in their supplied order."""
    with path.open(encoding="utf-8") as f:
        for line in f:
            a, b, level, count = line.strip().split("\t")
            x, y = (tuple(labels[t] for t in part.split()) for part in (a, b))
            if not (1 <= len(x) <= 3 and 1 <= len(y) <= 3 and 1 <= int(level) <= 3):
                raise ValueError(f"Invalid phrase in {path}")
            yield Link(x, y, int(level), int(count))


def rotate(items: list[Link]) -> list[Link]:
    """Rotate the English ends within width, round and support bands."""
    buckets: dict[tuple[int, ...], list[int]] = defaultdict(list)
    for i, e in enumerate(items):
        buckets[(len(e.x), len(e.y), e.level, e.count.bit_length())].append(i)
    shuffled = items.copy()
    rng = random.Random(PERMUTE)  # ruff: ignore[suspicious-non-cryptographic-random-usage]
    for bucket in buckets.values():
        rng.shuffle(bucket)
        for j, i in enumerate(bucket):
            donor = items[bucket[(j + len(bucket) // 2) % len(bucket)]]
            shuffled[i] = items[i]._replace(x=donor.x)
    return shuffled


def save_pairs(labels: Labels, path: Path, dest: Path) -> None:
    """Record pairs and the discovery-page exclusion list separately from later prose."""
    primary = list(links(labels, path / "exchanges.tsv"))
    numbered = {(e.x, e.y): i for i, e in enumerate(primary)}
    if len(numbered) != len(primary):
        raise ValueError("Repeated exchanges")
    with (dest / "pairs").open("wb") as f:
        for kind, items in enumerate(
            (
                primary,
                list(links(labels, path / "swapped" / "exchanges.tsv")),
                list(links(labels, path / "weak.tsv")),
                rotate(primary),
                list(links(labels, path / "skip1" / "exchanges.tsv")),
            )
        ):
            print("table", kind, len(items), "pairs")
            for e in items:
                f.write(
                    integers(
                        (
                            kind,
                            e.level,
                            e.count,
                            *e.x,
                            *([0] * (3 - len(e.x))),
                            *e.y,
                            *([0] * (3 - len(e.y))),
                        )
                    )
                )
    with (
        (dest / "excluded").open("wb") as f,
        (path / "witnesses.tsv").open(encoding="utf-8") as rows,
    ):
        for line in rows:
            a, b, row, *_ = line.strip().split("\t")
            key = (
                tuple(labels[t] for t in a.split()),
                tuple(labels[t] for t in b.split()),
            )
            f.write(integers((numbered[key], int(row))))


def setup(root: Path = HOME, dest: Path = OUT) -> None:
    """Only training words enter the two position tables."""
    encode_training(root, dest)
    subprocess.run([compile_tool(dest, "index"), dest], check=True)


def prepare_pairs(root: Path = HOME, dest: Path = OUT) -> None:
    """Convert only the learner's published pairs."""
    save_pairs(vocabulary(dest), root / "mobility", dest)
    digest(
        [
            dest / x
            for x in (
                "words",
                "letters",
                "en.text",
                "simple.text",
                "en.index",
                "simple.index",
                "pairs",
                "excluded",
            )
        ],
        dest / "train.sha256",
    )


def make_openings(root: Path, dest: Path, side: str, split: str, folder: Path) -> None:
    """Keep every prompt on one side of the article pairing."""
    names = vocabulary(dest)
    folder.mkdir(exist_ok=True, parents=True)
    n = len(names)
    rows, count = encode(names, root / f"{split}.{side}.txt", folder / "given")
    print(folder, rows, "rows", count, "positions", flush=True)
    with (folder / "new").open("w", encoding="utf-8") as f:
        for token, i in names.items():
            if i > n:
                print(token, file=f)


def issue(program: Path, dest: Path, folder: Path, side: str) -> None:
    """Write and hash decisions before scoring."""
    with TemporaryDirectory(dir=folder) as tmp:
        replies = Path(tmp) / "answers"
        subprocess.run([program, dest, folder / "given", side, replies], check=True)
        replies.replace(folder / "answers")
    digest([folder / f for f in ("given", "new", "answers")], folder / "issued.sha256")


def main() -> None:
    """Run from the repository root."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=("train", "pairs", *PARTS))
    parser.add_argument("--side", choices=EDITIONS)
    parser.add_argument("--different", action="store_true")
    args = parser.parse_args()
    if args.part == "train":
        setup()
        return
    if args.part == "pairs":
        prepare_pairs()
        return
    program = compile_tool(OUT, "writer")
    source = HOME / "different" if args.different else HOME
    dest = OUT / "different" if args.different else OUT
    for side in (args.side,) if args.side else EDITIONS:
        folder = dest / f"{args.part}.{side}"
        make_openings(source, OUT, side, args.part, folder)
        issue(program, OUT, folder, side)


if __name__ == "__main__":
    main()
