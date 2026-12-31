"""Expose training answers by full proposed interval, without trial metadata."""

from __future__ import annotations

from pathlib import Path
from struct import Struct
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.corpus.articles.lookup import mapped
from ai.training.prose.combined.run import stamp
from ai.training.prose.free.echo.natural.cases import ANSWER, Evidence

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.prose.live.names import Words

SIZE = Struct("<I")
SITE = Struct("<III")


def records(source: Path) -> Iterator[tuple[bytes, bytes]]:
    """Require one fixed-size training answer per proposed span."""
    with mapped(source / "questions") as q, mapped(source / "answers") as a:
        pos = 0
        for offset in range(0, len(a), ANSWER.size):
            (width,) = SIZE.unpack_from(q, pos)
            end = pos + (width + 1) * 4
            if not 7 <= width <= 36 or end > len(q):
                raise ValueError("Invalid proposed interval")
            yield q[pos:end], a[offset : offset + ANSWER.size]
            pos = end
        if pos != len(q):
            raise ValueError("Surplus proposed intervals")


def publish(source: Path, target: Path) -> None:
    """Strip question order and multiplicity. Move the training sites unchanged."""
    unique: dict[bytes, bytes] = {}
    for key, value in records(source):
        if len(value) != ANSWER.size or unique.setdefault(key, value) != value:
            raise ValueError("Inconsistent cached answer")
    target.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=target) as tmp:
        stage = Path(tmp)
        with (stage / "questions").open("wb") as q, (stage / "answers").open("wb") as a:
            for key in sorted(unique):
                q.write(key)
                a.write(unique[key])
        paths = [(stage / k).replace(target / k) for k in ("questions", "answers")]
        paths.append((source / "sites").replace(target / "sites"))
        stamp(paths, stage / "cache.sha256")
        (stage / "cache.sha256").replace(target / "cache.sha256")


def lookup(cache: Path) -> dict[Words, Evidence]:
    """Use ordinary indexing to require a hit for each independently stated span."""
    table: dict[Words, Evidence] = {}
    for key, value in records(cache):
        span = tuple(memoryview(key).cast("I")[1:])
        e = Evidence(*ANSWER.unpack(value))
        e.flags(len(span) - 6)
        if span in table:
            raise ValueError("Duplicate training query")
        table[span] = e
    return table
