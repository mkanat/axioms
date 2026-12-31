"""Check every retained verse against eBible.org's separate plain-text export."""

from __future__ import annotations

from typing import TYPE_CHECKING
from zipfile import ZipFile

from ai.training.corpus.editions.archive import fetch
from ai.training.corpus.editions.lookup import DEST, SOURCES, Ref
from ai.training.corpus.editions.usfm import normalize

if TYPE_CHECKING:
    from pathlib import Path

USFM = {
    "SOL": "SNG",
    "EZE": "EZK",
    "JOE": "JOL",
    "NAH": "NAM",
    "MAR": "MRK",
    "JOH": "JHN",
    "PHI": "PHP",
    "JAM": "JAS",
    "1JO": "1JN",
    "2JO": "2JN",
    "3JO": "3JN",
}


def parse(raw: str) -> dict[Ref, str]:
    """Resolve the eleven book abbreviation differences before matching records."""
    results: dict[Ref, str] = {}
    for line in raw.splitlines():
        name, address, text = line.split(" ", 2)
        chapter, verse = address.split(":")
        ref = Ref(USFM.get(name, name), int(chapter), int(verse))
        if ref in results:
            raise ValueError(f"Duplicate reference {ref}")
        results[ref] = normalize(text)
    return results


def load(edition: str, root: Path = DEST) -> dict[Ref, str]:
    """Read the pinned VPL file. Every line has an explicit key."""
    with ZipFile(fetch(edition, "vpl", root)) as f:
        return parse(f.read(f"{SOURCES[edition]}_vpl.txt").decode("utf-8-sig"))
