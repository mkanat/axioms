"""Build separate name and scoring tables from the SABR Lahman People file."""

from __future__ import annotations

import csv
import hashlib
import io
import re
import subprocess
from collections import Counter
from dataclasses import dataclass
from datetime import date
from operator import itemgetter
from typing import TYPE_CHECKING

from ai.training.corpus.prepare import ROOT
from ai.training.paragraph_facts.learn import masked
from ai.training.paragraph_facts.reference.prepare import earlier, folded

if TYPE_CHECKING:
    from collections.abc import Iterable
    from pathlib import Path

PRIVATE = ROOT / "paragraph_facts" / "baseball"
URL = (
    "https://sabr.box.com/index.php?rm=box_download_shared_file"
    "&shared_name=y1prhc795jk8zvmelfd3jq7tl389y6cd&file_id=f_2084263017537"
)
SOURCE = "9ee97110fc88b2c4ad72684577d696875035049e74a45cb93238458df8563c58"
OUTPUTS = {
    "people.tsv": "4f2ed782743c2018ffbc47974ffc6b5872b9406b1d6e41992790f48cd171524b",
    "answers.tsv": "6b8791244ae8686677247dac4e3519a920f992711d18ae4bf0e1e74dc7a10680",
}
type Row = dict[str, str]


@dataclass(frozen=True)
class Entry:
    """One supplied name and the six fields reserved for scoring."""

    player: str
    name: str
    answers: tuple[str, ...]


def download() -> bytes:
    """Follow the public SABR Box link to its temporary HTTPS download."""
    return subprocess.run(
        [
            "curl",
            "--fail",
            "--silent",
            "--show-error",
            "--location",
            "--proto",
            "=https",
            "--max-filesize",
            "3500000",
            "--max-time",
            "90",
            "--retry",
            "2",
            URL,
        ],
        check=True,
        stdout=subprocess.PIPE,
    ).stdout


def records(path: Path) -> list[Row]:
    """Verify the original bytes before parsing or caching a new response."""
    data = path.read_bytes() if path.exists() else download()
    digest = hashlib.sha256(data).hexdigest()
    if digest != SOURCE:
        raise ValueError(
            f"Expected the SABR 2025 People.csv snapshot (SHA-256 {SOURCE}), "
            f"received {len(data)} bytes (SHA-256 {digest})"
        )
    rows = list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"), newline="")))
    if not path.exists():
        path.write_bytes(data)
    return rows


def name(row: Row) -> str:
    """Use the first and last names as recorded, including any initials."""
    return row["nameFirst"].strip() + " " + row["nameLast"].strip()


def valid_date(value: str) -> bool:
    """Require a real calendar date in YYYY-MM-DD form."""
    try:
        return date.fromisoformat(value).isoformat() == value
    except ValueError:
        return False


def select(rows: list[Row], prior: set[str], counts: Counter[str]) -> list[Entry]:
    """Count names across the entire source before any eligibility filters."""
    frequencies = Counter(folded(name(row)) for row in rows)
    selected: list[Entry] = []
    for row in sorted(rows, key=itemgetter("playerID")):
        birth, death = row["birthYear"], row["deathYear"]
        start, end = row["birthCity"], row["deathCity"]
        debut, final = row["debut"], row["finalGame"]
        full = name(row)
        key = folded(full)
        if not row["nameFirst"].strip() or not row["nameLast"].strip():
            counts["missing name"] += 1
        elif not start.strip() or not end.strip():
            counts["missing city"] += 1
        elif not all(re.fullmatch(r"[1-9][0-9]{3}", y) for y in (birth, death)):
            counts["missing or invalid year"] += 1
        elif not birth < death < "2023":
            counts["life dates out of range"] += 1
        elif not valid_date(debut) or not valid_date(final):
            counts["missing or invalid game date"] += 1
        elif not debut <= final < "2023-01-01":
            counts["game dates out of range"] += 1
        elif frequencies[key] > 1:
            counts["ambiguous name"] += 1
        elif key in prior:
            counts["earlier subject"] += 1
        else:
            answers = (birth, death, start, end, debut[:4], final[:4])
            selected.append(Entry(row["playerID"], full, answers))
            if folded(start) == folded(end):
                counts["same city label"] += 1
                counts["same label with different state or country"] += (
                    row["birthState"] != row["deathState"]
                    or row["birthCountry"] != row["deathCountry"]
                )
            counts["same game date"] += debut == final
            counts["same game year"] += debut[:4] == final[:4]
    return selected


def tsv(rows: Iterable[tuple[str, ...]]) -> bytes:
    """Serialize headerless UTF-8 lines without changing or quoting labels."""
    lines: list[str] = []
    for row in rows:
        if any(re.search(r"[\t\r\n]", value) for value in row):
            raise ValueError("Invalid TSV field")
        lines.append("\t".join(row) + "\n")
    return "".join(lines).encode()


def write(directory: Path, selected: list[Entry]) -> None:
    """Verify both tables before writing either one."""
    tables = {
        "people.tsv": tsv((e.player, e.name) for e in selected),
        "answers.tsv": tsv((e.player, *e.answers) for e in selected),
    }
    for filename, data in tables.items():
        digest = hashlib.sha256(data).hexdigest()
        if digest != OUTPUTS[filename]:
            raise ValueError(f"Unexpected {filename} (SHA-256 {digest})")
    for filename, data in tables.items():
        path = directory / filename
        if not path.exists() or path.read_bytes() != data:
            path.write_bytes(data)


def main() -> None:
    """Reproduce the panel without reading article text or predictions."""
    PRIVATE.mkdir(parents=True, exist_ok=True)
    rows = records(PRIVATE / "People.csv")
    prior = masked().union(*earlier().values())
    counts: Counter[str] = Counter()
    selected = select(rows, prior, counts)
    print(len(rows), "records,", len(prior), "prior names,", len(selected), "selected")
    print(dict(counts))
    write(PRIVATE, selected)
    for filename, digest in OUTPUTS.items():
        print(digest, PRIVATE / filename)


if __name__ == "__main__":
    main()
