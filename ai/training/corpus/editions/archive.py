"""Pin the eBible.org book files independently of changing ZIP timestamps."""

from __future__ import annotations

import hashlib
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from ai.training.corpus.editions.lookup import BOOKS, DEST, SOURCES

HERE = Path(__file__).parent
BASE = "https://ebible.org/Scriptures"


def filenames(source: str, kind: str, archive: ZipFile) -> dict[str, str]:
    """Require one name for every input. Do not unpack the archive."""
    if kind == "vpl":
        names = {source: f"{source}_vpl.txt"}
    elif kind == "usfm":
        names = {}
        for name in archive.namelist():
            if name.endswith(f"{source}.usfm") and name[3:6] in BOOKS:
                book = name[3:6]
                if book in names:
                    raise ValueError(f"Two files for {book}")
                names[book] = name
        if names.keys() != set(BOOKS):
            raise ValueError("Incorrect list of books")
    else:
        raise ValueError("Unknown source format")
    if any(archive.namelist().count(n) != 1 for n in names.values()):
        raise ValueError("Missing or duplicated archive member")
    return names


def combined(path: Path, source: str, kind: str) -> str:
    """Hash sorted lines 'digest  member-name' with the final newline included."""
    digest = hashlib.sha256()
    with ZipFile(path) as f:
        for name in sorted(filenames(source, kind, f).values()):
            if f.getinfo(name).file_size > 16 * 1024 * 1024:
                raise ValueError("Unexpected member size")
            value = hashlib.sha256(f.read(name)).hexdigest()
            digest.update(f"{value}  {name}\n".encode())
    return digest.hexdigest()


def table(name: str) -> dict[str, str]:
    """Load checksums by basename."""
    return {
        Path(path).name: checksum
        for checksum, path in (
            line.split()
            for line in (HERE / name).read_text(encoding="utf-8").splitlines()
        )
    }


def verify(path: Path, source: str, kind: str) -> None:
    """Accept repackaging only if every book used is still byte-identical."""
    expected = table("books.sha256")[path.name]
    if combined(path, source, kind) != expected:
        raise ValueError(
            f"Source member changed in {path}. Reuse the cached December 2026 archive."
        )
    with path.open("rb") as f:
        if (
            hashlib.file_digest(f, "sha256").hexdigest()
            != table("raw.sha256")[path.name]
        ):
            print(f"{path.name} repackaged, used files unchanged")


def fetch(edition: str, kind: str, root: Path = DEST) -> Path:
    """Read cached files or fetch one source, verifying all content on both paths."""
    source = SOURCES[edition]
    if kind not in {"usfm", "vpl"}:
        raise ValueError("Unknown source format")
    path = root / "raw" / f"{source}_{kind}.zip"
    if path.exists():
        verify(path, source, kind)
        return path
    path.parent.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=path.parent) as tmp:
        temp = Path(tmp) / path.name
        subprocess.run(
            [
                "curl",
                "-fsSL",
                "--retry",
                "3",
                "--max-time",
                "120",
                f"{BASE}/{path.name}",
                "-o",
                temp,
            ],
            check=True,
        )
        verify(temp, source, kind)
        temp.replace(path)
    return path
