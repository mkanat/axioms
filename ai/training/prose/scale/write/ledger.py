"""Exchange writer decisions in the same format as the free prose study."""

from __future__ import annotations

import hashlib
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.free.metrics import Result
from ai.training.prose.scale.shared import TAGS, folder

if TYPE_CHECKING:
    from collections.abc import Generator, Iterator
    from pathlib import Path


def parents(tag: str) -> tuple[str, ...]:
    """Look up the next smaller training draws on this ladder."""
    k = TAGS.index(tag)
    if tag == "full":
        return TAGS[k - 2 : k]
    return (TAGS[k - 2],) if k >= 2 else ()


def root(base: Path, split: str) -> Path:
    """Return the location of these experiments separate from prompts and training."""
    if split not in {"dev", "test"}:
        raise ValueError(split)
    return folder(base) / "write" / split


class Position(NamedTuple):
    """Describe the observed sites immediately before a decision."""

    n: int
    width: int
    sites: int
    pages: int
    whole_votes: int
    column_votes: int
    flags: int
    missing_prefix: int
    missing_last: int


def placements(path: Path) -> Generator[Position]:
    """Decode ordered support records and reject impossible combinations."""
    n = -1
    with (path / "placements.tsv").open(encoding="ascii") as f:
        if tuple(next(f).split()) != Position._fields:
            raise ValueError("Unknown support record")
        for line in f:
            p = Position(*map(int, line.split()))
            if (
                p.n <= n
                or min(p) < 0
                or p.missing_last != int(not p.width)
                or p.missing_prefix < p.missing_last
            ):
                raise ValueError(p)
            if p.width:
                if not (
                    1 <= p.pages <= p.sites
                    and 1 <= p.whole_votes <= p.column_votes <= p.sites
                ):
                    raise ValueError(p)
            elif any(p[2:7]):
                raise ValueError(p)
            yield p
            n = p.n


def decisions(
    folder: Path, tag: str, *, limit: int = 6
) -> Iterator[tuple[int, Result]]:
    """Read one whole answer at a time, leaving the End outside the written words."""
    n = -1
    with (folder / f"{tag}.tsv").open(encoding="ascii") as f:
        for line in f:
            i, stop, row = line.rstrip("\n").split("\t")
            words = tuple(map(int, row.split()))
            if int(i) <= n or any(w <= 0 for w in words):
                raise ValueError((i, words))
            if (
                stop not in {"End", "limit", "abstain"}
                or len(words) > limit
                or ((stop == "limit") != (len(words) == limit))
            ):
                raise ValueError((i, stop, words))
            if stop == "abstain" and limit == 6 and words:
                raise ValueError("Partial direct decision without End")
            n = int(i)
            yield n, Result(words, stop)


def fingerprint(path: Path) -> str:
    """Sum all file bytes before looking at any withheld answers."""
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def manifest(path: Path) -> str:
    """Identify every file used for comparing one training draw."""
    return "".join(
        f"{fingerprint(f)}  {f.relative_to(path)}\n"
        for f in sorted(path.rglob("*.tsv"))
    )


def check(path: Path) -> None:
    """Reject any missing, extra or altered file."""
    given = (path / "issued.sha256").read_text(encoding="ascii")
    if not given or manifest(path) != given:
        raise ValueError(("Changed answers", path))
