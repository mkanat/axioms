"""Preserve exact case on the existing English training paragraphs."""

from __future__ import annotations

import argparse
import subprocess
from typing import TYPE_CHECKING

from ai.training.alternates.common import ARTICLES, DATA, compile_scan
from ai.training.alternates.terms import create

if TYPE_CHECKING:
    from pathlib import Path


def flags(word: str) -> int:
    """Retain alphabetic, capital edge and one-symbol distinctions."""
    if not word.isalpha():
        return 0
    return 1 + 2 * word[0].isupper() + 4 * (len(word) > 1)


def encode(source: Path, folder: Path) -> None:
    """Assign Mass numbers and count pages without reading any editorial information."""
    subprocess.run([compile_scan("encode", folder), source, folder], check=True)
    with (folder / "words").open(encoding="utf-8") as f:
        data = bytes(flags(s.rstrip("\n")) for s in f)
    if len(data) * 8 != (folder / "counts").stat().st_size:
        raise ValueError("Mismatched frequency and spelling files")
    (folder / "flags").write_bytes(data)


def inventory(source: Path, folder: Path, minimum: int = 128) -> None:
    """Keep complete alphabetic Masses from at least the specified number of pages."""
    subprocess.run(
        [compile_scan("inventory", folder), source, folder, str(minimum)], check=True
    )
    create(folder)


def sample(source: Path, folder: Path, size: int = 64) -> None:
    """Keep an equal number of training pages for each retained spelling."""
    subprocess.run(
        [compile_scan("sample", folder), source, folder, str(size)], check=True
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=["encode", "inventory", "sample"])
    match parser.parse_args().step:
        case "encode":
            encode(ARTICLES, DATA)
        case "inventory":
            inventory(ARTICLES, DATA)
        case "sample":
            sample(ARTICLES, DATA)
