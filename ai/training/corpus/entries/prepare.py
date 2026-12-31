"""Keep English lexical entries from the raw English-language Wiktionary edition."""

from __future__ import annotations

import gzip
import hashlib
import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.corpus.prepare import ROOT

if TYPE_CHECKING:
    from collections.abc import Iterable

DEST = ROOT / "entries"
ARCHIVE = "raw-wiktextract-data.jsonl.gz"
URL = "https://kaikki.org/dictionary/" + ARCHIVE
SIZE = 3_082_476_978
SHA256 = "5ff2c072f8099f2d2ce484bd6957bf179f046d2ad37bc36555edf8bb84cb5291"
ENGLISH = "english.jsonl"
ROWS = "rows.tsv"


def digest(path: Path) -> str:
    """Calculate the digest of a large file in bounded memory."""
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def check(path: Path) -> None:
    """Reject incomplete transfers and changes at the upstream URL."""
    if path.stat().st_size != SIZE or digest(path) != SHA256:
        raise ValueError(f"Different Wiktionary archive at {path}. See README.md.")


def archive(destination: Path) -> Path:
    """Verify both cached downloads and new transfers before use."""
    destination.mkdir(parents=True, exist_ok=True)
    path = destination / ARCHIVE
    if path.exists():
        check(path)
        return path
    temporary = path.with_suffix(".gz.part")
    if not temporary.exists() or temporary.stat().st_size < SIZE:
        subprocess.run(
            [
                "curl",
                "--fail",
                "--location",
                "--silent",
                "--show-error",
                "--retry",
                "3",
                "--continue-at",
                "-",
                "--output",
                temporary,
                URL,
            ],
            check=True,
        )
    check(temporary)
    temporary.replace(path)
    return path


def extract(source: Iterable[bytes], destination: Path) -> tuple[int, int]:
    """Save complete English records verbatim and their original line numbers."""
    total = kept = offset = 0
    with (
        (destination / ENGLISH).open("wb") as english,
        (destination / ROWS).open("w", encoding="ascii") as rows,
    ):
        for total, raw in enumerate(source, 1):
            record: dict[str, object] = json.loads(raw)
            if (record.get("lang_code") == "en") != (record.get("lang") == "English"):
                raise ValueError(f"Inconsistent English label at line {total}")
            if record.get("lang_code") == "en":
                if not raw.endswith(b"\n"):
                    raise ValueError(f"Incomplete line {total}")
                english.write(raw)
                print(total - 1, offset, len(raw), sep="\t", file=rows)
                offset += len(raw)
                kept += 1
            if total % 1_000_000 == 0:
                print(total, kept, flush=True)
    if not kept:
        raise ValueError("No English entries")
    return total, kept


def run(destination: Path = DEST) -> None:
    """Publish only after reading the entire archive including its gzip footer."""
    path = archive(destination)
    with TemporaryDirectory(dir=destination) as tmp:
        stage = Path(tmp)
        with gzip.open(path, "rb") as stream:
            total, kept = extract(stream, stage)
        for name in (ENGLISH, ROWS):
            (stage / name).replace(destination / name)
    print("Source records", total, "English entries", kept)


if __name__ == "__main__":
    run()
