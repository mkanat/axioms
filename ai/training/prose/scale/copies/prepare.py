"""Multiply whole training articles without introducing a new paragraph."""

from __future__ import annotations

import argparse
import shutil
import subprocess
from array import array
from itertools import groupby
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.completion.index import Index
from ai.training.prose.combined.run import stamp
from ai.training.prose.prepare import page_rows
from ai.training.prose.run import compile_program, home
from ai.training.prose.scale.shared import folder

if TYPE_CHECKING:
    from typing import BinaryIO

SMALL = ("a4096", "b4096")
FACTORS = (8, 64)
ARMS = ("once", "same8", "new8", "same64", "new64")


def root(base: Path) -> Path:
    """Locate the copy controls including all training and decisions."""
    return folder(base) / "copies"


def write(out: BinaryIO, values: array[int]) -> None:
    """Write unsigned four-byte positions and keep a bounded output buffer."""
    if values.itemsize != 4:
        raise ValueError("Use four-byte unsigned integers")
    values.tofile(out)
    del values[:]


def postings(
    index: Index, target: Path, owner: array[int], boundaries: list[int], factor: int
) -> None:
    """Keep all copies of a spelling in triple order, then physical order."""
    words = index.text

    def group(p: int) -> tuple[int, int, int]:
        a = words[p - 1]
        return a, words[p - 2] if a else 0, owner[p]

    pending = array("I")
    with (target / "positions").open("wb") as out:
        for low, high in zip(index.counts, index.counts[1:], strict=False):
            # Within a single triple, retain the original sites in this
            # article in order, then those in copy 2 and so on.
            for (_, _, article), items in groupby(index.positions[low:high], group):
                start = boundaries[article]
                length = boundaries[article + 1] - start
                positions = list(items)
                shift = (factor - 1) * (start - 2)
                if len(positions) == 1:
                    a = positions[0] + shift
                    pending.extend(range(a, a + length * factor, length))
                else:
                    for i in range(factor):
                        d = shift + i * length
                        pending.extend(p + d for p in positions)
            if len(pending) >= 1_000_000:
                write(out, pending)
        write(out, pending)
    counts = array("I", (n * factor for n in index.counts))
    if counts[-1] * 4 != (target / "positions").stat().st_size:
        raise ValueError("Inconsistent posting count")
    with (target / "counts").open("wb") as f:
        write(f, counts)


def duplicate(source: Path, dest: Path, factor: int) -> None:
    """Repeat each article consecutively, assigning one or several page labels."""
    index = Index(source / "links" / "index")
    if factor < 1 or (len(index.text) - 2) * factor + 2 >= 2**32 - 1:
        raise ValueError("Invalid amount of repeated text")
    a, b = dest / f"same{factor}", dest / f"new{factor}"
    for path in (a, b):
        (path / "links/index").mkdir(parents=True)
        (path / "prose/train").mkdir(parents=True)
    train = a / "links" / "index"
    boundaries = [2]
    owner = array("I", [0, 0])
    starts = array("I", [2])
    together = array("I")
    distinct = array("I")
    r = 0
    with (
        (source / "links" / "train.pages").open(encoding="utf-8") as labels,
        (train / "text").open("wb") as text,
    ):
        text.write(b"\x00" * 8)
        for i, _, n in page_rows(labels):
            u, v = index.starts[r], index.starts[r + n]
            if u != boundaries[-1]:
                raise ValueError("Unassigned source rows")
            boundaries.append(v)
            owner.extend(array("I", [i]) * (v - u))
            data = index.text[u:v].cast("B")
            for k in range(factor):
                text.write(data)
                d = (factor - 1) * (u - 2) + k * (v - u)
                starts.extend(x + d for x in index.starts[r + 1 : r + n + 1])
                together.extend(array("I", [i]) * n)
                distinct.extend(array("I", [i * factor + k]) * n)
            r += n
        if r + 1 != len(index.starts) or starts[-1] * 4 != text.tell():
            raise ValueError("Missing paragraph")
    for path, values in (
        (train / "starts", starts),
        (a / "prose/train/pages", together),
        (b / "prose/train/pages", distinct),
    ):
        with path.open("wb") as f:
            write(f, values)
    postings(index, train, owner, boundaries, factor)
    for path in ("links/index/words", "prose/train/letters"):
        shutil.copyfile(source / path, a / path)
    for name in ("text", "starts", "positions", "counts", "words"):
        (b / "links/index" / name).hardlink_to(train / name)
    (b / "prose/train/letters").hardlink_to(a / "prose/train/letters")


def prepare(source: Path, dest: Path, work: Path, factor: int) -> None:
    """Reuse only the artifacts independent of page labels across the two arms."""
    duplicate(source, dest, factor)
    same, new = dest / f"same{factor}", dest / f"new{factor}"
    (same / "prose/returns").mkdir()
    subprocess.run([work / "prose/returns/previous", same], check=True)
    (new / "prose/returns").mkdir()
    for name in ("bits", "earlier", "offset"):
        (new / "prose/returns" / name).hardlink_to(same / "prose/returns" / name)
    for path in (same, new):
        catalog = path / "prose/literal/catalog"
        catalog.mkdir(parents=True)
        subprocess.run(
            [work / "prose/literal/catalog", path, catalog, "1", "1024"], check=True
        )
        (path / "prose/literal/worker-0").unlink()
        (path / "prose/live").mkdir()
        for name in ("inspect", "joint"):
            shutil.copy2(work / "prose/live" / name, path / "prose/live" / name)


def build(base: Path) -> None:
    """Build the eight duplicate sets from the two smallest independent indexes."""
    target = root(base)
    target.mkdir(parents=True, exist_ok=True)
    if any((target / tag).exists() for tag in SMALL):
        raise FileExistsError("Copy indexes already exist")
    with TemporaryDirectory(dir=target) as tmp:
        work = Path(tmp)
        for item in (
            "returns/previous",
            "literal/catalog",
            "live/inspect",
            "live/joint",
        ):
            compile_program(item, work)
        for tag in SMALL:
            source = folder(base) / "compact" / tag
            stage = work / tag
            for f in FACTORS:
                print(tag, f, flush=True)
                prepare(source, stage, work, f)
            stage.rename(target / tag)
        paths = [
            p
            for k in SMALL
            for p in sorted((target / k).rglob("*"))
            if p.is_file() and "live" not in p.parts
        ]
        stamp(paths, work / "copies.sha256")
        (work / "copies.sha256").replace(target / "copies.sha256")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pilot", action="store_true")
    args = p.parse_args()
    build(home(pilot=args.pilot))
