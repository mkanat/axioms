"""Ask how far more book text can make up for fewer closely aligned forms."""

from __future__ import annotations

import argparse
import subprocess
from contextlib import ExitStack
from heapq import merge
from pathlib import Path
from struct import Struct
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.completion import build_large
from ai.training.completion.index import Index
from ai.training.corpus.prepare import number
from ai.training.corpus.tatoeba import words
from ai.training.utterances.changes import cells, decide, save
from ai.training.utterances.cross import Corpus, agreement, compare, matched
from ai.training.utterances.matched import BOOKS, UTTERANCES, WORK
from ai.training.utterances.observe import MAX_WORDS, OUT, observe, records
from ai.training.utterances.prose import PG, segments

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.utterances.changes import Key, Vote

FULL = WORK / "all-books"
SIZES = range(4, MAX_WORDS + 1)


def extract(folder: Path) -> None:
    """Split into files by length to bound the size of each deduplication."""
    with ExitStack() as stack:
        files = {
            n: stack.enter_context((folder / f"{n}.txt").open("w", encoding="utf-8"))
            for n in SIZES
        }
        with (PG / "train.txt").open(encoding="utf-8") as train:
            for row, line in enumerate(train, 1):
                for _, body in segments(line, 3):
                    if len(body) <= MAX_WORDS + 1:
                        print(" ".join(body), file=files[len(body) - 1])
                if row % 5_000_000 == 0:
                    print(row, "paragraphs", flush=True)


def order(line: str) -> tuple[int, str]:
    """Keep the relative order of common rows at both scales."""
    return number("order " + line.removesuffix("\n")), line


def deduplicate(folder: Path, n: int) -> None:
    """Give each distinct row one place independent of its repetition count."""
    with (folder / f"{n}.txt").open(encoding="utf-8") as rows:
        unique = list(set(rows))
    unique.sort(key=order)
    print(n, len(unique), flush=True)
    with (folder / f"{n}.ordered").open("w", encoding="utf-8") as target:
        target.writelines(unique)


def assemble(folder: Path) -> None:
    """Merge all lengths for source selection and overlap screening."""
    with ExitStack() as stack:
        files = [
            stack.enter_context((folder / f"{n}.ordered").open(encoding="utf-8"))
            for n in SIZES
        ]
        with (
            (FULL / "train.txt").open("w", encoding="utf-8") as train,
            (FULL / "normalized" / "train.txt").open("w", encoding="utf-8") as norm,
        ):
            for text in merge(*files, key=order):
                train.write(text)
                print(words(text), file=norm)


def extract_all() -> None:
    """Use all simple PG-19 training units independent of Tatoeba frequencies."""
    (FULL / "normalized").mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=FULL) as name:
        folder = Path(name)
        extract(folder)
        for n in SIZES:
            deduplicate(folder, n)
        assemble(folder)


def index() -> None:
    """Use the shared large-index implementation to limit peak memory."""
    executable = FULL / "order"
    cpp = Path(build_large.__file__).with_name("order.cpp")
    subprocess.run(["g++", "-O3", "-std=c++20", cpp, "-o", executable], check=True)
    for source, output in (
        (FULL, FULL / "index"),
        (FULL / "normalized", FULL / "normalized"),
    ):
        output.mkdir(exist_ok=True)
        build_large.prepare(source / "train.txt", output)
        subprocess.run([executable, output], check=True)
        build_large.audit(Index(output))


def partition(book: Index, path: Path) -> Iterator[tuple[Key, Vote]]:
    """Keep every vote and countervote for each ordered opening in one file."""
    row = Struct("IIII")
    with TemporaryDirectory(dir=path.parent) as folder:
        paths = [Path(folder) / str(i) for i in range(32)]
        with ExitStack() as stack:
            files = [stack.enter_context(p.open("wb")) for p in paths]
            for x, y, u, v, _ in cells(book, path, "after"):
                files[hash((x, y)) % len(files)].write(row.pack(x, y, u, v))
        for piece in paths:
            yield from decide((x, y, u, v, 0) for x, y, u, v in records(piece))


def train() -> None:
    """Use the same observation bounds and decide on the complete counts."""
    book = Index(FULL / "index")
    observe(book, FULL / "pairs")
    save(partition(book, FULL / "pairs"), "after", FULL)


def evaluate() -> None:
    """Apply the stricter overlap exclusions to both scales of training."""
    tests = matched(Index(OUT / "normalized"), Index(FULL / "normalized"))
    for scale, folder in (("sample", BOOKS), ("all", FULL)):
        corpora = {"tatoeba": Corpus.read(UTTERANCES), "pg19": Corpus.read(folder)}
        print(
            scale,
            "training decisions",
            dict(agreement(corpora["tatoeba"], corpora["pg19"])),
        )
        for label, items in tests.items():
            compare(f"{scale}-{label}", items, corpora)


if __name__ == "__main__":
    tasks = {
        "extract": extract_all,
        "index": index,
        "train": train,
        "evaluate": evaluate,
    }
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=list(tasks))
    tasks[parser.parse_args().task]()
