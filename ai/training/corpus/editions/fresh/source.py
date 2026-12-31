"""Verify the published archives and compare every verse across two exports."""

from __future__ import annotations

import hashlib
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from ai.training.corpus.editions import archive, plain, usfm
from ai.training.corpus.editions.fresh.lookup import DEST
from ai.training.corpus.editions.lookup import BOOKS, Ref

HERE = Path(__file__).parent
SOURCES = {"one": "engwebster", "two": "enggnv"}
type Verses = dict[Ref, usfm.Verse]


def digest(path: Path) -> str:
    """Read a file in blocks to obtain its SHA-256."""
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def checksums(name: str) -> dict[str, str]:
    """Index a checksum file by basename."""
    result: dict[str, str] = {}
    for line in (HERE / name).read_text(encoding="utf-8").splitlines():
        value, path = line.split()
        key = Path(path).name
        if key in result:
            raise ValueError(f"Duplicate checksum for {key}")
        result[key] = value
    return result


def verify(path: Path, source: str, kind: str) -> None:
    """Allow repackaging only when every used member is byte-identical."""
    if archive.combined(path, source, kind) != checksums("books.sha256")[path.name]:
        raise ValueError(f"Changed input in {path}. Reuse the pinned archive.")
    if digest(path) != checksums("raw.sha256")[path.name]:
        print(f"{path.name} repackaged, used files unchanged")


def fetch(source: str, kind: str, root: Path) -> Path:
    """Cache each verified archive without extracting it to disk."""
    if source not in SOURCES.values() or kind not in {"usfm", "vpl"}:
        raise ValueError("Unknown source or export")
    path = root / "raw" / f"{source}_{kind}.zip"
    if path.exists():
        verify(path, source, kind)
        return path
    path.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=path.parent) as folder:
        tmp = Path(folder) / path.name
        subprocess.run(
            [
                "curl",
                "-fsSL",
                "--proto",
                "=https",
                "--retry",
                "3",
                "--max-time",
                "120",
                "--max-filesize",
                "16777216",
                f"{archive.BASE}/{path.name}",
                "-o",
                tmp,
            ],
            check=True,
        )
        verify(tmp, source, kind)
        tmp.replace(path)
    return path


def compare(table: Verses, vpl: dict[Ref, str]) -> None:
    """Reject any difference in coverage, order, spelling or punctuation."""
    if list(table) != list(vpl):
        raise ValueError("USFM and VPL addresses differ")
    for ref, item in table.items():
        if item.ref != ref or " ".join(item.tokens) != vpl[ref]:
            raise ValueError(f"Export mismatch at {ref}")
        if item.lacuna or not any(t[0].isalpha() for t in item.tokens):
            raise ValueError(f"Incomplete text at {ref}")


def load(edition: str, root: Path = DEST) -> Verses:
    """Check both exports for the same 66 books as the original six editions."""
    source = SOURCES[edition]
    with ZipFile(fetch(source, "usfm", root)) as files:
        names = archive.filenames(source, "usfm", files)
        table = {
            item.ref: item
            for book in BOOKS
            for item in usfm.parse(book, files.read(names[book]).decode("utf-8-sig"))
        }
    with ZipFile(fetch(source, "vpl", root)) as files:
        vpl = plain.parse(files.read(f"{source}_vpl.txt").decode("utf-8-sig"))
    compare(table, vpl)
    return table
