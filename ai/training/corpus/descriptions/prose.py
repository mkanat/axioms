"""Release first paragraphs before opening any corresponding description fields."""

from __future__ import annotations

import argparse
import hashlib
from collections import Counter
from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.corpus.descriptions.audit import held
from ai.training.corpus.descriptions.build import (
    Fields,
    Table,
    digest,
    first_prose,
    locations,
)
from ai.training.corpus.descriptions.lookup import DEST
from ai.training.corpus.links import fetch
from ai.training.corpus.links.plan import verify_ids
from ai.training.corpus.prepare import ROOT

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from typing import BinaryIO

    from ai.training.corpus.descriptions.build import Location


def origins(ledger: Iterable[Location], identifiers: Iterable[str]) -> Iterator[Fields]:
    """Join two metadata projections, using no original description value."""
    for where, row in zip(ledger, identifiers, strict=True):
        raw, version, key = row.rstrip("\n").split("\t")
        if where.page != int(raw) or where.revision != int(version):
            raise ValueError("Different page or revision in entity table")
        yield Fields(where, key if key != "-" else None, None)


def emit(
    destination: Path,
    source: BinaryIO,
    rows: Iterable[Fields],
    protected: set[str],
    expected: str,
) -> Counter[str]:
    """Apply the same paragraph range, text digest and entity screen as full preparation."""
    totals: Counter[str] = Counter()
    with ExitStack() as stack:
        table = Table(stack, destination)
        for item, candidate in first_prose(source, rows, expected):
            first = candidate
            if item.entity in protected:
                first = b"\n"
                totals["held"] += 1
            table.add(first)
            totals["pages"] += 1
            totals["available"] += len(first) > 1
            totals["tokens"] += first.count(b" ") + (len(first) > 1)
    return totals


def sha(path: Path) -> str:
    """Return a digest without converting the bytes."""
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def publish(staged: Path, directory: Path) -> None:
    """Leave existing files untouched and check consistency with any prior build."""
    paths = sorted(staged.iterdir())
    for path in paths:
        final = directory / path.name
        if final.exists() and sha(final) != sha(path):
            raise ValueError(f"Different existing projection {final}")
    for path in paths:
        final = directory / path.name
        if not final.exists():
            final.hardlink_to(path)
        print(sha(final), final)


def release(split: str) -> None:
    """Release no metadata about availability of descriptions."""
    verify_ids(ROOT / "structured")
    protected = held(split, DEST)
    source = fetch.DEST / f"{split}.txt"
    with (
        TemporaryDirectory(dir=DEST) as tmp,
        (DEST / f"{split}.entities").open(encoding="utf-8") as ids,
        source.open("rb", buffering=2**20) as text,
    ):
        stage = Path(tmp)
        records = origins(locations(split), ids)
        totals = emit(
            stage / f"{split}.first", text, records, protected, digest(source)
        )
        publish(stage, DEST)
        print(split, dict(totals))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    release(parser.parse_args().split)
