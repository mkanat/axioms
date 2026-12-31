"""Post-decision labels, with page IDs and revision dates used here only."""

from __future__ import annotations

from array import array
from datetime import date
from typing import TYPE_CHECKING

from ai.training.revisions.continuation.prepare import SOURCE

if TYPE_CHECKING:
    from pathlib import Path


def dates(folder: Path) -> bytes:
    """Separate old revisions in the newer export from later revision dates."""
    rows = {}
    with (SOURCE / f"{folder.name}.dates.tsv").open(encoding="ascii") as stream:
        for line in stream:
            page, rev, value = line.rstrip("\n").split("\t")
            stamp = date.fromisoformat(value)
            if page in rows:
                raise ValueError("Duplicated revision date")
            rows[page] = (rev, stamp)
    output = bytearray()
    with (folder / "labels").open(encoding="ascii") as stream:
        for line in stream:
            page, rev, _, _ = line.rstrip("\n").split("\t")
            expected, stamp = rows[page]
            if rev != expected:
                raise ValueError("Mismatched revision date")
            output.append(
                int(stamp >= date(2023, 10, 1)) + int(stamp >= date(2024, 1, 1))
            )
    return bytes(output)


def labels(folder: Path) -> None:
    """Record alphabetic status and cohort after decisions."""
    out = folder / "written"
    (out / "dates").write_bytes(dates(folder))
    with (out / "alphabetic").open("wb") as labels_file:
        for dest in (folder.parent / "train", folder):
            with (dest / "words").open(encoding="utf-8") as source:
                labels_file.write(bytes(s[:-1].isalpha() for s in source))


def spellings(folder: Path) -> None:
    """Remove every character except letters, preserving the assigned IDs."""
    out = folder / "written"
    with (out / "spelling").open("w", encoding="utf-8") as stream:
        for dest in (folder.parent / "train", folder):
            with (dest / "words").open(encoding="utf-8") as source:
                for s in source:
                    stream.write("".join(x for x in s if x.isalpha()) + "\n")


def external_rows(folder: Path) -> None:
    """Join labels after writing, auditing the ID, revision and first text."""
    source = SOURCE.parent / "links"
    rows: array[int] = array("I")
    claims: dict[int, tuple[int, int]] = {}
    with (folder / "labels").open(encoding="ascii") as f:
        for line in f:
            p, r, _, at = map(int, line.split())
            rows.append(at)
            claims[at] = (p, r)
    if len(rows) != len(claims):
        raise ValueError("Duplicated first paragraph")
    with (source / f"{folder.name}.pages").open(encoding="utf-8") as f:
        for line in f:
            p, r, _, _, a, b = map(int, line.split("\t", 6)[:6])
            if a in claims and b > a and claims.pop(a) != (p, r):
                raise ValueError("Different article at the same row")
    if claims:
        raise ValueError("Unmatched rows")
    with (folder / "written" / "external_rows").open("wb") as f:
        rows.tofile(f)
