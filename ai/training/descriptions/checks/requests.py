"""Release every visible starting request before accepting answers."""

from __future__ import annotations

import argparse
from hashlib import sha256
from itertools import islice
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Iterator

DATA = Path("tmp/symbols/descriptions")
WORK = DATA / "checks"
PILOT_TRAIN = 75_000
PILOT_DEV = 1_000


class Request(NamedTuple):
    """Keep the most recent paragraph and the visible part of the short row."""

    article: int
    prose: str
    prefix: tuple[str, ...]

    def line(self) -> str:
        """Encode one input line without the next token or number of positions left."""
        return f"{self.article}\t{len(self.prefix)}\t{self.prose}\t{' '.join(self.prefix)}\n"


def file_digest(path: Path) -> str:
    """Digest the on-disk representation."""
    digest = sha256()
    with path.open("rb") as stream:
        while block := stream.read(1 << 20):
            digest.update(block)
    return digest.hexdigest()


def verify(path: Path, *expected: Path) -> set[Path]:
    """Require unchanged files and any specified exact membership."""
    entries: set[Path] = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        digest, name = line.split("  ", 1)
        item = Path(name).resolve()
        if item in entries or file_digest(item) != digest:
            raise ValueError(f"Repeated or changed input {name}")
        entries.add(item)
    if not entries or (expected and entries != {p.resolve() for p in expected}):
        raise ValueError(f"Wrong input files in {path}")
    return entries


def fields(s: str) -> str:
    """Check the agreed one-space convention, permitting an empty row."""
    t = s.removesuffix("\n")
    if " ".join(t.split()) != t:
        raise ValueError("Input tokens must use exactly one space")
    return t


def blank(prose: Path, limit: int | None = None) -> Iterator[Request]:
    """Visit all articles without opening any label file."""
    with prose.open(encoding="utf-8") as rows:
        for i, s in enumerate(islice(rows, limit)):
            yield Request(i, fields(s), ())


def prefix(prose: Path, labels: Path, limit: int | None = None) -> Iterator[Request]:
    """Visit each nonempty prefix, including the one immediately before End."""
    with labels.open(encoding="utf-8") as rows:
        for p, s in zip(blank(prose, limit), islice(rows, limit), strict=True):
            words = tuple(fields(s).split())
            for width in range(1, len(words) + 1):
                yield Request(p.article, p.prose, words[:width])


def location(split: str, *, pilot: bool = False) -> Path:
    """Distinguish a rehearsal from a run on the complete source."""
    if split not in {"dev", "test"} or (pilot and split != "dev"):
        raise ValueError("Use dev only for the pilot")
    return WORK / "pilot" if pilot else WORK


def release(split: str, *, partial: bool = False, pilot: bool = False) -> Path:
    """Publish the complete ordered stream atomically with a digest."""
    folder = location(split, pilot=pilot)
    folder.mkdir(parents=True, exist_ok=True)
    limit = PILOT_DEV if pilot else None
    prose = DATA / f"{split}.first.txt"
    requests = (
        prefix(prose, DATA / f"{split}.clean.txt", limit)
        if partial
        else blank(prose, limit)
    )
    out = folder / f"{split}.{'prefix' if partial else 'blank'}.tsv"
    with TemporaryDirectory(dir=folder) as temp:
        path = Path(temp) / "requests"
        n = 0
        with path.open("w", encoding="utf-8") as f:
            for request in requests:
                f.write(request.line())
                n += 1
        digest = file_digest(path)
        path.replace(out)
    out.with_suffix(".sha256").write_text(f"{digest}  {out}\n", encoding="utf-8")
    print(out, n, "requests", digest)
    return out


if __name__ == "__main__":
    command = argparse.ArgumentParser(description=__doc__)
    command.add_argument("split", choices=("dev", "test"))
    command.add_argument("task", choices=("blank", "prefix"))
    command.add_argument("--pilot", action="store_true")
    args = command.parse_args()
    release(args.split, partial=args.task == "prefix", pilot=args.pilot)
