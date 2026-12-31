"""Tabulate exact and folded training openings before trying an exchanged order."""

from __future__ import annotations

import argparse
import subprocess
from array import array
from typing import TYPE_CHECKING

from ai.training.alternates.common import ARTICLES, DATA, compile_scan
from ai.training.alternates.layout.observe import select
from ai.training.alternates.terms import registry

if TYPE_CHECKING:
    from pathlib import Path

ROOT = DATA / "reversal"


def fold(root: Path) -> None:
    """Map case variants of words from any proposed spelling to the same number."""
    folder = root / "reversal"
    folder.mkdir(parents=True, exist_ok=True)
    words: dict[str, int] = {}
    for term in registry(root):
        for w in term.text.casefold().split():
            words.setdefault(w, len(words) + 1)
    with (
        (root / "words").open(encoding="utf-8") as f,
        (folder / "folded").open("wb") as out,
    ):
        codes = array("I", (words.get(w.rstrip("\n").casefold(), 0) for w in f))
        codes.tofile(out)


def count(source: Path, root: Path) -> None:
    """Look for forward attestations even as suffixes of longer expressions."""
    layout = select(root / "layout")
    if layout.gap != 1 or layout.first != 0:
        raise ValueError("Expected the observed arrangement")
    subprocess.run(
        [
            compile_scan("reversal/count", root),
            source,
            root,
            str(layout.before),
            str(layout.after),
        ],
        check=True,
    )


if __name__ == "__main__":
    argparse.ArgumentParser(description=__doc__).parse_args()
    fold(DATA)
    count(ARTICLES, DATA)
