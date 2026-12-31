"""Reissue all test comparisons from independently permuted sources without keys."""

from __future__ import annotations

import hashlib
import tempfile
from collections import defaultdict
from contextlib import chdir
from pathlib import Path

from ai.training.corpus.editions.lookup import DEST, EDITIONS
from ai.training.corpus.prepare import number
from ai.training.editions.discover import book_halves, bridges, train, write
from ai.training.editions.discover.common import (
    HERE,
    OUT,
    PAIRS,
    PRIMARY,
    compile_study,
    pair,
    panels,
)
from ai.training.editions.discover.quotas import assign


def digest(path: Path) -> str:
    """Take the exact byte digest of one file."""
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def expected() -> dict[Path, str]:
    """Verify each manifest against the original digests before comparing."""
    checks = (HERE / "provenance.sha256").read_text(encoding="ascii").splitlines()
    approved = {Path(name): stamp for stamp, name in (line.split() for line in checks)}
    records = {}
    for name in ("training.sha256", "issued.sha256"):
        path = OUT / name
        if digest(path) != approved[path]:
            raise ValueError(f"Manifest changed at {path}")
        for line in path.read_text(encoding="ascii").splitlines():
            stamp, file = line.split()
            records[Path(file)] = stamp
    return records


def verify(records: dict[Path, str], folder: Path) -> None:
    """Require exact agreement. Release the large temporary copies after each check."""
    for path in sorted(records):
        if not path.is_relative_to(folder):
            continue
        if digest(path) != records.pop(path):
            raise ValueError(f"Mismatch in reordered run at {path}")
        if path.suffix == ".bin":
            path.unlink()
    print("Checked", folder, flush=True)


def permute(src: Path, blocks: list[str] | None = None) -> None:
    """Sort rows independently in each edition using a different digest order."""
    lines = src.read_bytes().splitlines(keepends=True)
    labels = blocks if blocks is not None else ["all"] * len(lines)
    values: dict[str, list[int]] = defaultdict(list)
    for i, key in enumerate(labels):
        values[key].append(i)
    for group in values.values():
        group.sort(key=lambda i: number(f"discover-order-0 {src.name} {i}"))
    with (DEST / src.name).open("wb") as f:
        for key in labels:
            f.write(lines[values[key].pop()])


def separate(original: Path) -> None:
    """Prepare the book halves in a different workspace. Discard all labels."""
    target = (OUT / PRIMARY).resolve()
    with tempfile.TemporaryDirectory(dir=".") as tmp, chdir(tmp):
        DEST.mkdir(parents=True)
        books = [
            row.split()[0] for row in (original / "train.ids").read_bytes().splitlines()
        ]
        (DEST / "train.ids").write_bytes(b"\n".join(books) + b"\n")
        for edition in pair(PRIMARY):
            permute(
                original / f"train.{edition}.txt", [b.decode("ascii") for b in books]
            )
        book_halves.prepare(target)


def run() -> None:
    """Give the discovery and comparison programs only the original unordered texts."""
    original = DEST.resolve()
    records = expected()
    n = len(records)
    if DEST.is_absolute() or OUT.is_absolute() or ".." in OUT.parts:
        raise ValueError("Require local data directories for this temporary replay")
    with tempfile.TemporaryDirectory(dir=OUT) as tmp, chdir(tmp):
        DEST.mkdir(parents=True)
        for partition in ("train", "test"):
            for edition in EDITIONS:
                permute(original / f"{partition}.{edition}.txt")
        command = compile_study("discover")
        for key in (*PAIRS, *bridges.HELPERS):
            train.run(command, key)
        bridges.run()
        separate(original)
        book_halves.discover()
        assign(OUT / PRIMARY, book_halves.PARTS)
        if list(DEST.glob("*.ids")):
            raise ValueError("Keys in temporary workspace")
        for key in (*PAIRS, *bridges.HELPERS):
            verify(records, OUT / key / "train")
        for part in book_halves.PARTS:
            verify(records, OUT / PRIMARY / part / "train")
        command = compile_study("write")
        for key in PAIRS:
            for panel in panels(key):
                write.run(command, key, "test", panel)
                verify(records, OUT / key / "test" / panel)
        book_halves.compare("test")
        for part in book_halves.PARTS:
            verify(records, OUT / PRIMARY / part / "test")
        if records:
            raise ValueError(f"Missed {len(records)} checks")
        print("Verified", n, "files from independently reordered texts")


if __name__ == "__main__":
    run()
