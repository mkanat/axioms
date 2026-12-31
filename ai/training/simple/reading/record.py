"""Write short public tables and digests of reproducible local evidence."""

from __future__ import annotations

import csv
import hashlib
import io
from typing import TYPE_CHECKING

from ai.training.simple.reading.corpus import DATA, HERE

if TYPE_CHECKING:
    from collections.abc import Iterable
    from pathlib import Path

RESULTS = HERE / "results"


def tsv(columns: str, rows: Iterable[Iterable[object]]) -> str:
    """Avoid implicit quoting or variable widths in tabular results."""
    out = io.StringIO()
    fields = columns.split()
    if not fields or len(set(fields)) != len(fields):
        raise ValueError(columns)
    tab = csv.writer(
        out, delimiter="\t", lineterminator="\n", quoting=csv.QUOTE_NONE, quotechar=None
    )
    tab.writerow(fields)
    for item in rows:
        line = tuple(item)
        if len(line) != len(fields):
            raise ValueError((fields, line))
        tab.writerow(line)
    return out.getvalue()


def save(path: Path, contents: str, *, verify: bool = False) -> None:
    """Do not change public results after they have been published."""
    data = contents.encode("utf-8")
    if verify or path.exists():
        if path.read_bytes() != data:
            raise ValueError(f"Different results in {path}")
        return
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_bytes(data)


def report(part: str, filename: str, contents: str, *, verify: bool = False) -> None:
    """Put one study's results in its partition's directory."""
    save(RESULTS / part / filename, contents, verify=verify)


def rate(successes: float, n: int) -> str:
    """Represent zero denominators explicitly."""
    return f"{successes / n:.6f}" if n else "-"


def digest(paths: Iterable[Path]) -> str:
    """Allow verification with sha256sum from the root of the reading scratch area."""
    hashes = []
    for path in paths:
        with path.open("rb") as f:
            code = hashlib.file_digest(f, "sha256").hexdigest()
        hashes.append(f"{code}  {path.relative_to(DATA)}\n")
    return "".join(hashes)
