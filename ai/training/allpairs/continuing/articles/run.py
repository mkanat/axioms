"""Run the same writer on one opening per Wikipedia article."""

from __future__ import annotations

import argparse
import hashlib
import mmap
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.allpairs.continuing.run import (
    LIMIT,
    METHODS,
    MISSING,
    WORK,
    build,
    sha,
    writer,
)
from ai.training.completion.index import ROOT

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator, Sequence

HOME = Path(__file__).parent
DEST = WORK / "articles"
WIKI = ROOT / "links"
PROSE = ROOT / "prose"
WIDTH = 32
INVENTORY = Path("ai/training/corpus/links/index/prepared.sha256")


def ids(path: Path) -> memoryview[int]:
    """Read the little-endian unsigned tables on the corpus host."""
    with path.open("rb") as source:
        return memoryview(mmap.mmap(source.fileno(), 0, access=mmap.ACCESS_READ)).cast(
            "I"
        )


@dataclass(frozen=True)
class Opening:
    """Address one row, omitting title, article and offset from the query."""

    page: str
    row: int
    start: int

    def key(self) -> bytes:
        """Choose one eligible paragraph per article by stable order."""
        return hashlib.sha256(f"{self.page}/{self.row}".encode()).digest()

    @property
    def request(self) -> int:
        """Recover shared request number by removing the earlier End positions."""
        return self.start + WIDTH - 1 - self.row - 2


def choose(starts: Sequence[int], names: Sequence[str]) -> list[Opening]:
    """Select rows without looking at their contents."""
    if len(starts) != len(names) + 1:
        raise ValueError("Mismatched rows")
    best: dict[str, Opening] = {}
    for i, page in enumerate(names):
        if starts[i + 1] - starts[i] <= WIDTH:
            continue
        p = Opening(page, i, starts[i])
        if page not in best or p.key() < best[page].key():
            best[page] = p
    return sorted(best.values(), key=lambda p: p.row)


def openings(split: str) -> list[Opening]:
    """Restrict the pilot to 1,000 source articles."""
    names = (WIKI / f"{split}.ids").read_text(encoding="utf-8").splitlines()
    sample = choose(ids(PROSE / split / "starts"), names)
    return sample[:1000] if split == "dev" else sample


def wire(split: str, sample: list[Opening]) -> list[str]:
    """Check every chosen visible prefix against the original tokenized lines."""
    text = ids(PROSE / split / "text")
    size = len(ids(WIKI / "index/counts")) - 1
    questions = []
    needed: dict[int, str] = {}
    with (WIKI / f"{split}.txt").open(encoding="utf-8") as rows:
        for i, r in enumerate_row(rows, sample):
            words = r.casefold().split(None, WIDTH)[:WIDTH]
            q = sample[i]
            visible = text[q.start : q.start + WIDTH]
            for word, v in zip(words, visible, strict=True):
                if not v or needed.setdefault(v, word) != word:
                    raise ValueError("Inconsistent spelling")
            codes = " ".join(str(v if v < size else MISSING) for v in visible)
            questions.append(f"{i} {codes}\n")
    if len(questions) != len(sample):
        raise ValueError("Missing prompt")
    for start, path in [(0, WIKI / "index/words"), (size, PROSE / split / "new")]:
        with path.open(encoding="utf-8") as source:
            for v, line in enumerate(source, start=start):
                if v in needed and needed.pop(v) != line.rstrip("\n"):
                    raise ValueError(f"Bad vocabulary index {v}")
    if needed:
        raise ValueError("Unresolved spellings")
    return questions


def enumerate_row(
    rows: Iterable[str], sample: list[Opening]
) -> Iterator[tuple[int, str]]:
    """Read just the selected lines in prepared order."""
    cursor = 0
    for i, row in enumerate(rows):
        if cursor == len(sample):
            return
        if i == sample[cursor].row:
            yield cursor, row
            cursor += 1


def record(split: str) -> str:
    """Freeze rule, row identity, prompt and answer hashes."""
    paths = [
        HOME / "plan.md",
        HOME / "run.py",
        HOME.parent / "run.py",
        HOME.parent / "write.cpp",
        INVENTORY,
        WIKI / "train.ids",
        WIKI / f"{split}.txt",
        WIKI / f"{split}.ids",
        *(PROSE / split / name for name in ("text", "starts", "new")),
        DEST / split / "questions",
        DEST / split / "replies",
    ]
    return "".join(f"{sha(p)}  {p.resolve().relative_to(Path.cwd())}\n" for p in paths)


def publish(path: Path, content: str) -> None:
    """Check the stored digest if present."""
    if path.exists() and path.read_text(encoding="utf-8") != content:
        raise ValueError(f"Changed inputs or results for {path}")
    path.write_text(content, encoding="utf-8")


def chunks(split: str, workers: int) -> None:
    """Partition a fixed list across processes sharing read-only postings."""
    directory = DEST / split
    exe = directory / "write"
    build(exe)
    sample = openings(split)
    lines = wire(split, sample)
    print(split, len(lines), "prompts", flush=True)
    (directory / "questions").write_text("".join(lines), encoding="utf-8")
    if not 1 <= workers <= len(lines):
        raise ValueError("Invalid worker count")

    def part(j: int) -> Path:
        first = j * len(lines) // workers
        last = (j + 1) * len(lines) // workers
        output = directory / f"{j}.part"
        with output.open("wb") as f:
            subprocess.run(
                writer(exe, "links", LIMIT),
                input="".join(lines[first:last]).encode(),
                stdout=f,
                check=True,
            )
        with output.open("rb") as source:
            if sum(1 for _ in source) != (last - first) * len(METHODS):
                raise ValueError("Incomplete batch")
        return output

    with ThreadPoolExecutor(workers) as pool, (directory / "replies").open("wb") as out:
        for path in pool.map(part, range(workers)):
            with path.open("rb") as f:
                shutil.copyfileobj(f, out)
    publish(HOME / f"{split}.sha256", record(split))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--workers", type=int, default=1)
    options = parser.parse_args()
    chunks(options.split, options.workers)
