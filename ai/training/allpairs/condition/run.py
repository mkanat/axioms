"""Freeze blind forecasts using the recursive matrices in cells.cpp."""

from __future__ import annotations

import argparse
import hashlib
import subprocess
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable

HOME = Path(__file__).parent
DATA = Path("tmp/symbols")
TMP = DATA / "allpairs/condition"
STUDIES = ("brown", "books")
VIEWS = ("both", "prefix")


def compile_engine(output: Path) -> None:
    """Build the C++ engine for the two finite panels."""
    subprocess.run(
        [
            "g++",
            "-std=c++20",
            "-O3",
            "-Wall",
            "-Wextra",
            "-pedantic",
            str(HOME / "cells.cpp"),
            "-o",
            str(output),
        ],
        check=True,
    )


def read(path: Path) -> list[str]:
    """Read the prepared records."""
    return path.read_text(encoding="utf-8").splitlines()


def training(corpus: str, target: Path | None = None) -> dict[str, int]:
    """Index documents and words in order, tagging alphabetic words by sign."""
    words: dict[str, int] = {}
    docs: dict[str, int] = {}
    rows: list[str] = []
    base = DATA / corpus
    for doc, row in zip(
        read(base / "train.ids"), read(base / "train.txt"), strict=True
    ):
        vehicle = [str(docs.setdefault(doc, len(docs)))]
        for w in row.casefold().split():
            if w not in words:
                words[w] = (len(words) + 1) * (1 if w.isalpha() else -1)
            vehicle.append(str(words[w]))
        if target is not None:
            rows.append(" ".join(vehicle))
    if target is not None:
        target.write_text("\n".join(rows) + "\n", encoding="utf-8")
    return words


def clues(
    tokens: list[str], gap: int, words: dict[str, int], view: str
) -> list[tuple[int, int]]:
    """Return only visible labels, never coordinates from the withheld side."""
    if view not in VIEWS:
        raise ValueError(view)
    available = tokens[:gap] if view == "prefix" else tokens
    return sorted(
        (
            (i - gap, words.get(token.casefold(), 0))
            for i, token in enumerate(available)
            if i != gap
        ),
        key=lambda item: (abs(item[0]), item[0]),
    )


def prepare(corpus: str, split: str, words: dict[str, int], target: Path) -> None:
    """Write paired prompts. Each is given an opaque number for the final join."""
    with target.open("w", encoding="utf-8") as dest:
        for i, line in enumerate(read(DATA / corpus / f"{split}.tsv")):
            _, _, pos, row = line.split("\t")
            for j, view in enumerate(VIEWS):
                prompt = clues(row.split(), int(pos), words, view)
                print(2 * i + j, *(x for label in prompt for x in label), file=dest)


def sha(path: Path) -> str:
    """Fingerprint an input, forecasting rule, prompt or forecast."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def seal(directory: Path, split: str) -> str:
    """Bind all forecasts to the rules before reading answers back."""
    files: list[Path] = [
        HOME / name for name in ("plan.md", "run.py", "cells.cpp", "score.py")
    ]
    for corpus in STUDIES:
        files.extend(
            DATA / corpus / name
            for name in (
                "train.txt",
                "train.ids",
                f"{split}.tsv",
                f"{split}.txt",
                f"{split}.ids",
            )
        )
        files.extend(
            directory / f"{corpus}.{kind}" for kind in ("train", "prompts", "replies")
        )
    return "".join(
        f"{sha(path)}  {path.relative_to(Path.cwd()) if path.is_absolute() else path}\n"
        for path in files
    )


def check_data(files: Iterable[Path]) -> None:
    """Compare inputs with the original training project manifest."""
    original = {
        Path(path): key
        for line in read(HOME / "../../corpus/prepared.sha256")
        for key, path in [line.split()]
    }
    for path in files:
        if original[path] != sha(path):
            raise ValueError(f"Prepared corpus changed at {path}")


def forecast(split: str) -> None:
    """Compile once and run both panels. Publish hashes, no raw corpus strings."""
    directory = TMP / split
    directory.mkdir(parents=True, exist_ok=True)
    exe = directory / "cells"
    compile_engine(exe)
    for corpus in STUDIES:
        print(split, corpus, flush=True)
        check_data(
            DATA / corpus / name
            for name in ("train.txt", "train.ids", f"{split}.txt", f"{split}.ids")
        )
        train = directory / f"{corpus}.train"
        prompts = directory / f"{corpus}.prompts"
        replies = directory / f"{corpus}.replies"
        prepare(corpus, split, training(corpus, train), prompts)
        with prompts.open("rb") as source, replies.open("wb") as dest:
            subprocess.run(
                [str(exe), str(train)], stdin=source, stdout=dest, check=True
            )
    sealed = seal(directory, split)
    record = HOME / f"{split}.sha256"
    if record.exists() and record.read_text(encoding="utf-8") != sealed:
        raise ValueError("Forecasts or rules differ from the original run")
    record.write_text(sealed, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    forecast(parser.parse_args().split)
