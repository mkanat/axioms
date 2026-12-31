"""Check the independent census and index each article's first repeated six."""

from __future__ import annotations

import csv
from hashlib import file_digest
from pathlib import Path

from ai.training.prose.free.echo.reading.design import ORIGINAL, Pair
from ai.training.prose.free.sample import GROUPS

type Index = dict[tuple[str, int, str], tuple[Pair, str]]

SOURCES = {
    ("0", "0"): "neither",
    ("1", "0"): "training",
    ("0", "1"): "supplied",
    ("1", "1"): "both",
}


def check(path: Path, manifest: Path) -> None:
    """Require this exact file in the upstream release manifest."""
    entries = {}
    for line in manifest.read_text(encoding="utf-8").splitlines():
        digest, filename = line.split("  ", 1)
        entries[Path(filename).resolve()] = digest
    with path.open("rb") as stream:
        actual = file_digest(stream, "sha256").hexdigest()
    if entries.get(path.resolve()) != actual:
        raise ValueError(("Changed census file", path))


def census(inputs: Path, folder: Path) -> Index:
    """Check the original issues before joining their independent measurements."""
    for group in GROUPS:
        check(inputs / group / "issued.sha256", folder / "inputs.sha256")
    ledger = folder / "repeats.tsv"
    check(ledger, folder / "results.sha256")
    index: Index = {}
    with ledger.open(encoding="ascii", newline="") as stream:
        for row in csv.DictReader(stream, delimiter="\t"):
            if row["method"] not in {ORIGINAL, "author"}:
                continue
            key = row["sample"], int(row["n"]), row["method"]
            start = int(row["start"])
            pair = Pair(start - int(row["d"]), start)
            source = SOURCES[(row["exact"], row["h_exact"])]
            if key not in index or pair.second < index[key][0].second:
                index[key] = pair, source
            elif pair == index[key][0]:
                raise ValueError(("Duplicate first repeat", key))
    return index
