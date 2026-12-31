"""Check incoming packet responses without computing a score or showing answers."""

from __future__ import annotations

import argparse
import json
from hashlib import sha256
from typing import TYPE_CHECKING

from ai.training.descriptions.checks.reading.identity.ratings import parse_pair
from ai.training.descriptions.checks.reading.inputs import HOUSE
from ai.training.descriptions.checks.reading.judgments import parse

if TYPE_CHECKING:
    from collections.abc import Iterable
    from pathlib import Path


def valid(key: str, line: str, *, identity: bool) -> bool:
    """Check only the key and allowed field values."""
    try:
        if identity:
            parse_pair(key, line)
        else:
            parse(key, line)
    except ValueError:
        return False
    return True


def retained(
    folder: Path, reader: int, answers: dict[str, str], *, identity: bool
) -> bool:
    """After a repair, require every previous valid judgment to be untouched."""
    for backup in (folder / "repairs").glob(f"r{reader}.*.tsv"):
        for line in backup.read_text(encoding="utf-8").splitlines():
            key = line.partition("\t")[0]
            if (
                key in answers
                and valid(key, line, identity=identity)
                and answers[key] != line
            ):
                return False
    return True


def response(folder: Path, reader: int, *, identity: bool) -> str:
    """Return the positions of malformed records, leaving valid ones untouched."""
    packet = folder / f"p{reader}.jsonl"
    source = packet.read_bytes()
    digest = f"{sha256(source).hexdigest()}  {packet.name}"
    if (
        digest
        not in (folder / "packets.sha256").read_text(encoding="utf-8").splitlines()
    ):
        raise ValueError(f"Changed packet for reader {reader}")
    expected = [json.loads(row)[0] for row in source.splitlines()]
    answer = folder / f"r{reader}.tsv"
    if not answer.exists():
        return "no response yet"
    rows = answer.read_text(encoding="utf-8").splitlines()
    if len(rows) != len(expected):
        return f"expected {len(expected)} rows, received {len(rows)}"
    invalid = [
        i
        for i, (key, line) in enumerate(zip(expected, rows, strict=True), 1)
        if not valid(key, line, identity=identity)
    ]
    if invalid:
        return f"invalid lines {invalid}"
    answers = dict(zip(expected, rows, strict=True))
    if not retained(folder, reader, answers, identity=identity):
        return "valid replies changed during repair"
    return ""


def validate(folder: Path, readers: Iterable[int], *, identity: bool) -> bool:
    """Allow the original reader to correct only omissions and format errors."""
    valid = 0
    passed = True
    for i in readers:
        problem = response(folder, i, identity=identity)
        if problem:
            print(f"reader {i} {problem}")
            passed = False
        else:
            valid += 1
    print(valid, "valid responses")
    return passed


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("panel", choices=("main", "identity"))
    parser.add_argument("readers", nargs="+", type=int)
    args = parser.parse_args()
    paired = args.panel == "identity"
    base = (HOUSE / "identity" if paired else HOUSE) / args.split
    if not validate(base, args.readers, identity=paired):
        raise SystemExit(1)
