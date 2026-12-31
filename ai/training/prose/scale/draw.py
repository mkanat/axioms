"""Select common article openings from lengths and page IDs before reading labels."""

from __future__ import annotations

import argparse
import hashlib
import itertools
from bisect import bisect_right
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.corpus.articles.lookup import mapped
from ai.training.prose.combined.run import stamp
from ai.training.prose.free.sample import Opening, write
from ai.training.prose.prepare import page_rows
from ai.training.prose.run import home
from ai.training.prose.scale.shared import PARTS, draw, folder, group, sample

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator


def digest(path: Path) -> str:
    """Use a full checksum when a previously sealed file exists."""
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def publish(outputs: Iterable[Path], where: Path) -> None:
    """Write files once, allowing an identical result on rerun."""
    files = list(outputs)
    for p in files:
        dest = where / p.name
        if dest.exists() and digest(dest) != digest(p):
            raise ValueError(f"Another draw exists at {dest}")
    for p in files:
        dest = where / p.name
        if not dest.exists():
            p.replace(dest)


def groups(base: Path, *, pilot: bool) -> None:
    """Record training article membership once, including empty articles."""
    target = folder(base)
    target.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=target) as tmp:
        out = Path(tmp) / "groups"
        index = Path(tmp) / "groups.sha256"
        with (base / "links" / "train.pages").open(encoding="utf-8") as f:
            values = bytes(
                group(page_id, pilot=pilot) for _, page_id, _ in page_rows(f)
            )
        if set(values) != set(range(10)):
            raise ValueError("Unoccupied group in either ladder")
        out.write_bytes(values)
        publish([out], target)
        stamp([target / "groups"], index)
        publish([index], target)
        print(
            len(values), "articles", *[values.count(k) for k in range(10)], flush=True
        )


def offsets(page_id: int, n: int) -> tuple[int, list[int]]:
    """Use a uniform start and up to eleven evenly spaced additional positions."""
    if n <= 0:
        raise ValueError("Need a nonempty article")
    first = draw("cut", page_id, n)
    others: set[int] = set()
    if not draw("dense", page_id, 16):
        others.update((first + i * n // 12) % n for i in range(1, 12))
        others.discard(first)
    return first, sorted(others)


def questions(base: Path, split: str) -> Iterator[tuple[Opening, bool, bool]]:
    """Read only page boundaries, IDs and paragraph lengths. Keep source order."""
    given = base / "prose" / split
    pages = memoryview(mapped(given / "pages")).cast("I")
    starts = memoryview(mapped(given / "starts")).cast("I")
    if len(starts) != len(pages) + 1 or starts[0] != 2:
        raise ValueError("Wrong paragraph map")
    begin = [x - r - 2 for r, x in enumerate(starts)]
    if any(a >= b for a, b in itertools.pairwise(begin)):
        raise ValueError("Empty paragraph")
    row = 0
    with (base / "links" / (split + ".pages")).open(encoding="utf-8") as f:
        for page, page_id, count in page_rows(f):
            if not count:
                continue
            end = row + count
            if any(p != page for p in pages[row:end]):
                raise ValueError("Article offsets disagree")
            first, extra = offsets(page_id, begin[end] - begin[row])
            free = not draw("free", page_id, 8)
            for i in sorted([first, *extra]):
                n = begin[row] + i
                r = bisect_right(begin, n, row, end) - 1
                yield (
                    Opening(n, page, r, n - begin[r] + 1),
                    i == first,
                    i == first and free,
                )
            row = end
    if row != len(pages):
        raise ValueError("Unclaimed paragraphs")


def choose(base: Path, split: str) -> None:
    """Publish one fixed selection for all training samples and writers."""
    files = {key: sample(base, split, key) for key in PARTS}
    target = folder(base)
    target.mkdir(parents=True, exist_ok=True)
    rows = {key: list[Opening]() for key in PARTS}
    for q, main, free in questions(base, split):
        rows["wide"].append(q)
        rows["" if main else "dense"].append(q)
        if free:
            rows["free"].append(q)
    with TemporaryDirectory(dir=target) as tmp:
        for k, selected in rows.items():
            print(split, k or "main", len(selected))
            write(Path(tmp) / files[k].name, selected)
        publish((Path(tmp) / p.name for p in files.values()), target)
        index = Path(tmp) / f"{split}.sha256"
        stamp(list(files.values()), index)
        publish([index], target)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("split", choices=("train", "dev", "test"))
    p.add_argument("--pilot", action="store_true")
    arg = p.parse_args()
    if arg.pilot and arg.split == "test":
        p.error("The pilot has development only")
    source = home(pilot=arg.pilot)
    if arg.split == "train":
        groups(source, pilot=arg.pilot)
    else:
        choose(source, arg.split)
