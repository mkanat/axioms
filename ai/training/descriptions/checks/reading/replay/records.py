"""Shared archive and packet checks for both forms of blind reading."""

from __future__ import annotations

import re
from collections import defaultdict
from hashlib import sha256
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.checks.reading.replay.sample import require

if TYPE_CHECKING:
    from pathlib import Path

type Table = dict[tuple[str, ...], tuple[int, ...]]
type Display = tuple[int, str]
type Votes = dict[Display, list[str]]
type ReaderPages = dict[int, set[int]]


class Card(NamedTuple):
    """One ticket, its displayed text and, for pairs, its paragraph order."""

    reader: int
    ticket: str
    display: Display
    reverse: int = 0


class Folders(NamedTuple):
    """Private dispatch directory and published results directory."""

    work: Path
    archive: Path


def manifest(work: Path, readers: int, last: str) -> list[str]:
    """Bind the complete packet roster and private files to the dispatch digest."""
    names = [f"p{i}.jsonl" for i in range(readers)]
    require(
        {p.name for p in work.glob("p*.jsonl")} == set(names), "Packet roster differs"
    )
    seal = "".join(
        f"{sha256((work / name).read_bytes()).hexdigest()}  {name}\n"
        for name in [*names, "private.tsv", last]
    )
    require(
        (work / "packets.sha256").read_bytes() == seal.encode(), "Invalid packet seal"
    )
    return names


def table(path: Path, header: str, expected: Table) -> None:
    """Consume the expected rows by key, rejecting duplicates and omissions."""
    rows = path.read_text(encoding="utf-8").splitlines()
    if expected:
        require(
            rows and rows.pop(0).split("\t") == header.split(),
            f"Columns changed in {path.name}",
        )
    keys = len(next(iter(expected), ()))
    for row in rows:
        fields = row.split("\t")
        key = tuple(fields[:keys])
        require(
            key in expected and fields[keys:] == list(map(str, expected.pop(key))),
            f"Invalid {path.name} count or duplicate row",
        )
    require(not expected, f"Rows missing from {path.name}")


def _originals(work: Path, issued: dict[int, list[str]]) -> None:
    paths = {p.name for p in work.iterdir() if re.fullmatch(r"r[0-9]+\.tsv", p.name)}
    require(
        paths == {f"r{reader}.tsv" for reader in issued}, "Reader sheet roster differs"
    )
    for reader, lines in issued.items():
        content = (work / f"r{reader}.tsv").read_text(encoding="utf-8").splitlines()
        require(content == lines, f"Reader {reader} sheet and archive disagree")


def ratings(
    folders: Folders,
    cards: list[Card],
    *,
    paired: bool,
    raw: bool,
) -> tuple[Votes, ReaderPages, dict[int, list[str]]]:
    """Recover judgments in both display order and canonical article order."""
    work, archive = folders
    require(
        (archive / "packets.sha256").read_bytes()
        == (work / "packets.sha256").read_bytes(),
        "Archived packet seal changed",
    )
    header, *entries = (
        (archive / "ratings.tsv").read_text(encoding="utf-8").splitlines()
    )
    fields = (
        "a_subject\ta_evidence\tb_subject\tb_evidence"
        if paired
        else "subject\tevidence"
    )
    require(header == f"reader\tticket\tform\t{fields}", "Invalid rating schema")
    pattern = re.compile(r"[01](?:\t[012]){4}" if paired else r"[01](?:\t[012]){2}")
    votes: Votes = defaultdict(list)
    seen: ReaderPages = defaultdict(set)
    issued: dict[int, list[str]] = defaultdict(list)
    by_reader: dict[int, list[str]] = defaultdict(list)
    for card, row in zip(cards, entries, strict=True):
        j, ticket, rating = row.split("\t", 2)
        require(
            j == str(card.reader) and ticket == card.ticket, "Wrong ticket or reader"
        )
        require(pattern.fullmatch(rating) is not None, "Invalid judgment")
        code = rating.replace("\t", "")
        votes[card.display].append(
            code[0] + code[3:] + code[1:3] if card.reverse else code
        )
        seen[card.reader].add(card.display[0])
        issued[card.reader].append(ticket + "\t" + rating)
        by_reader[card.reader].append(code)
    require(all(len(v) == 2 for v in votes.values()), "Incorrect number of judgments")
    if raw:
        _originals(work, issued)
    return votes, seen, by_reader
