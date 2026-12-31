"""Prepare independent English alternatives once, checking IDs before decoding."""

from __future__ import annotations

import hashlib
import json
import sys
from array import array
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.corpus.encyclopedia import DEST
from ai.training.simple.align.prepare import DATA, MAX, WORK

STUDY = WORK / "open"
FORM = (1 << 29) - 1
LOWER = 1 << 29
DIGIT = 1 << 30
UPPER = 1 << 31


def excluded(data: Path) -> set[bytes]:
    """Take only the English page ID, the first field of either training roster."""
    result: set[bytes] = set()
    for folder in (data, data / "different"):
        with (folder / "train.meta").open("rb") as rows:
            for line in rows:
                page, tab, _ = line.partition(b"\t")
                if not tab or not page.isdigit() or page in result:
                    raise ValueError("Invalid training page ID")
                result.add(page)
    return result


def held(page: bytes) -> bool:
    """Exclude both later subdivisions of ordinary training before using text."""
    return int.from_bytes(hashlib.sha256(b"simple:" + page).digest(), "big") % 100 < 15


class Codes:
    """Cache recent surface forms separately from the persistent folded alphabet."""

    def __init__(self) -> None:
        """Reuse alphabet numbers when the surface cache fills up."""
        self.alphabet: dict[bytes, int] = {}
        self.surface: dict[bytes, int] = {}

    def add(self, word: bytes) -> int:
        """Use the direct study's tests with more bits for this larger alphabet."""
        value = 0
        text = word.decode("utf-8")
        if any(c.isalnum() for c in text):
            spelling = text.casefold().encode("utf-8")
            value = self.alphabet.setdefault(spelling, len(self.alphabet) + 1)
            if value > FORM:
                raise ValueError("Too many spellings")
            if text.isalpha() and text.islower():
                value |= LOWER
            if any(c.isdigit() for c in text):
                value |= DIGIT
            if any(c.isupper() for c in text):
                value |= UPPER
        if len(self.surface) >= 500_000:
            self.surface.clear()
        self.surface[word] = value
        return value

    def encode(self, raw: bytes) -> array[int]:
        """Apply the hidden mask to every recurrence of a folded opening spelling."""
        tokens = raw.split(b" ", MAX)[:MAX] if raw else []
        words = [
            v if (v := self.surface.get(t)) is not None else self.add(t) for t in tokens
        ]
        opening = {t & FORM for t in words[:4]}
        for i, t in enumerate(words):
            if t & LOWER and t & FORM in opening:
                words[i] = t ^ LOWER
        return array("I", [len(words), *words])


def scan(source: Path, data: Path, folder: Path) -> dict[str, int]:
    """Never materialize a decoded paragraph until it passes both exclusions."""
    if sys.byteorder != "little" or array("I").itemsize != 4:
        raise ValueError("Expected four-byte little-endian integers")
    paired = excluded(data)
    found: set[bytes] = set()
    ids = Codes()
    rows = tokens = withheld = 0
    with (
        (source / "train.ids").open("rb") as pages,
        (source / "train.txt").open("rb") as leads,
        (folder / "positions").open("wb") as output,
        (folder / "exposure").open("wb") as exposure,
    ):
        for page_line, text_line in zip(pages, leads, strict=True):
            page = page_line.strip()
            if not page.isdigit():
                raise ValueError("Expected decimal page IDs")
            if held(page):
                withheld += 1
                continue
            if page in paired:
                if page in found:
                    raise ValueError("Repeated paired page")
                found.add(page)
                continue
            raw = text_line.removesuffix(b"\n")
            fingerprint = hashlib.sha256(raw.decode().casefold().encode()).digest()
            exposure.write(fingerprint)
            record = ids.encode(raw)
            output.write(record)
            tokens += record[0]
            rows += 1
            if rows % 500_000 == 0:
                print(rows, "added,", len(ids.alphabet), "spellings", flush=True)
    if found != paired:
        raise ValueError("Training pages missing or assigned elsewhere")
    with (folder / "words").open("wb") as out:
        for spelling in ids.alphabet:
            out.write(spelling + b"\n")
    counts = {
        "added": rows,
        "positions": tokens,
        "spellings": len(ids.alphabet),
        "excluded_paired": len(found),
        "excluded_assignment": withheld,
    }
    (folder / "counts.json").write_text(json.dumps(counts) + "\n", encoding="ascii")
    return counts


def build(source: Path = DEST, data: Path = DATA, study: Path = STUDY) -> None:
    """Publish only a complete new cache."""
    study.mkdir(parents=True, exist_ok=True)
    result = study / "cache"
    if result.exists():
        raise FileExistsError(result)
    with TemporaryDirectory(dir=study) as d:
        stage = Path(d)
        totals = scan(source, data, stage)
        stage.replace(result)
    print(totals)


if __name__ == "__main__":
    build()
