"""Keep the separate SABR cohort with incomplete first or last game dates."""

from __future__ import annotations

import hashlib
import re
from collections import Counter
from operator import itemgetter
from typing import TYPE_CHECKING

from ai.training.paragraph_facts.baseball import prepare
from ai.training.paragraph_facts.learn import masked
from ai.training.paragraph_facts.reference.prepare import earlier, folded

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.paragraph_facts.baseball.prepare import Row

OUTPUTS = {
    "extra-people.tsv": "145989f8748ac3f1f73497459dafd49ab63c08c4eeb9ec9d53d49c9ffefeb87c",
    "extra-answers.tsv": "44eb68980ae27fe3394eae947d78d8e5f88df1cd79b2e1719cafedeca366062b",
}


def verify(filename: str, data: bytes, expected: str) -> None:
    """Reject changes to either the previous roster or a new table."""
    digest = hashlib.sha256(data).hexdigest()
    if digest != expected:
        raise ValueError(f"Unexpected {filename} (SHA-256 {digest})")


def previous(rows: list[Row]) -> set[str]:
    """Reconstruct the first panel in memory and verify its exact name table."""
    prior = masked().union(*earlier().values())
    first = prepare.select(rows, prior, Counter())
    data = prepare.tsv((e.player, e.name) for e in first)
    verify("people.tsv", data, prepare.OUTPUTS["people.tsv"])
    prior.update(folded(e.name) for e in first)
    return prior


def select(rows: list[Row], prior: set[str], counts: Counter[str]) -> list[Row]:
    """Start at the first panel's missing or invalid game date exclusion."""
    frequencies = Counter(folded(prepare.name(row)) for row in rows)
    selected: list[Row] = []
    for row in sorted(rows, key=itemgetter("playerID")):
        fields = ("nameFirst", "nameLast", "birthCity", "deathCity")
        if not all(row[field].strip() for field in fields):
            continue
        birth, death = row["birthYear"], row["deathYear"]
        if not all(re.fullmatch(r"[1-9][0-9]{3}", y) for y in (birth, death)):
            continue
        if not birth < death < "2023":
            continue
        debut = prepare.valid_date(row["debut"])
        final = prepare.valid_date(row["finalGame"])
        if debut and final:
            continue
        counts["incomplete game dates"] += 1
        key = folded(prepare.name(row))
        if frequencies[key] > 1:
            counts["ambiguous name"] += 1
        elif key in prior:
            counts["earlier subject"] += 1
        else:
            selected.append(row)
            counts["missing both"] += not debut and not final
            counts["missing debut only"] += not debut and final
            counts["missing final only"] += debut and not final
            counts["same city label"] += folded(row["birthCity"]) == folded(
                row["deathCity"]
            )
    return selected


def write(directory: Path, selected: list[Row]) -> None:
    """Pin the four scoring fields separately from the ID and display name."""
    tables = {
        "extra-people.tsv": prepare.tsv(
            (row["playerID"], prepare.name(row)) for row in selected
        ),
        "extra-answers.tsv": prepare.tsv(
            (
                row["playerID"],
                row["birthYear"],
                row["deathYear"],
                row["birthCity"],
                row["deathCity"],
            )
            for row in selected
        ),
    }
    for filename, data in tables.items():
        verify(filename, data, OUTPUTS[filename])
    for filename, data in tables.items():
        path = directory / filename
        if not path.exists() or path.read_bytes() != data:
            path.write_bytes(data)


def main() -> None:
    """Build both new tables from the same verified People.csv snapshot."""
    directory = prepare.PRIVATE
    directory.mkdir(parents=True, exist_ok=True)
    rows = prepare.records(directory / "People.csv")
    prior = previous(rows)
    counts: Counter[str] = Counter()
    selected = select(rows, prior, counts)
    print(len(rows), "records,", len(prior), "prior names,", len(selected), "selected")
    print(dict(counts))
    write(directory, selected)
    for filename, digest in OUTPUTS.items():
        print(digest, directory / filename)


if __name__ == "__main__":
    main()
