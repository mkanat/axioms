"""Build independent US state scoring tables for both SABR cohorts."""

from __future__ import annotations

import argparse
import re
import subprocess
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from typing import TYPE_CHECKING, override

from ai.training.paragraph_facts.baseball import extra, prepare

if TYPE_CHECKING:
    from ai.training.paragraph_facts.baseball.prepare import Row

URL = "https://pe.usps.com/text/pub28/28apb.htm"
USER_AGENT = "Axioms/1.0 (postal abbreviations reference)"
REFERENCE = "00b75c9bb2cf84ef787a419c9d36e2de28d29fca37b4421abec22ad2abf2c381"
UNMAPPED = "<unmapped>"
ROSTERS = {
    "people.tsv": prepare.OUTPUTS["people.tsv"],
    "extra-people.tsv": extra.OUTPUTS["extra-people.tsv"],
}
OUTPUTS = {
    "states.tsv": "16724762bfa00a6b93e07166e29991765fa9fe3a746209b923b247d1d0de4caa",
    "extra-states.tsv": "0de1c33feb9371290ac34f3dbbd1d728c268dd9944127e2b672c089af06a147e",
}


class Appendix(HTMLParser):
    """Read only the State/Possession table, stopping at its closing tag."""

    def __init__(self) -> None:
        """Start outside the target table with an empty code map."""
        super().__init__()
        self.names: dict[str, str] = {}
        self.active = False
        self.found = False
        self.row: list[str] = []
        self.cell: list[str] | None = None

    @override
    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        """Begin a row or accumulate a cell across inline markup."""
        if tag == "tr":
            self.row = []
        elif tag in {"th", "td"}:
            self.cell = []

    @override
    def handle_data(self, data: str) -> None:
        """Collect text inside cells, including decoded character references."""
        if self.cell is not None:
            self.cell.append(data)

    @override
    def handle_endtag(self, tag: str) -> None:
        """Recognize the header and reject ambiguous or malformed entries."""
        if tag in {"th", "td"} and self.cell is not None:
            self.row.append(" ".join("".join(self.cell).split()))
            self.cell = None
        elif tag == "table":
            self.active = False
        elif tag == "tr" and self.row == ["State/Possession", "Abbreviation"]:
            if self.found:
                raise ValueError("Duplicate state table in Appendix B")
            self.found = self.active = True
        elif tag == "tr" and self.active:
            if len(self.row) != 2:
                raise ValueError("Unexpected state table row")
            name, code = self.row
            if not name or not re.fullmatch(r"[A-Z]{2}", code) or code in self.names:
                raise ValueError("Invalid or repeated state abbreviation")
            self.names[code] = name


def abbreviations(html: bytes) -> dict[str, str]:
    """Pin all code and name pairs independently of the surrounding website."""
    parser = Appendix()
    parser.feed(html.decode("utf-8-sig"))
    parser.close()
    if not parser.found or parser.active:
        raise ValueError("Missing or incomplete state table in Appendix B")
    data = prepare.tsv(sorted(parser.names.items()))
    extra.verify("Appendix B state table", data, REFERENCE)
    return parser.names


def download() -> bytes:
    """Request Publication 28 as HTML and keep the response in memory."""
    return subprocess.run(
        [
            "curl",
            "--fail",
            "--silent",
            "--show-error",
            "--location",
            "--proto",
            "=https",
            "--user-agent",
            USER_AGENT,
            "--header",
            "Accept: text/html",
            "--max-filesize",
            "1000000",
            "--max-time",
            "60",
            "--retry",
            "2",
            URL,
        ],
        stdout=subprocess.PIPE,
        check=True,
    ).stdout


def expand(country: str, state: str, names: dict[str, str]) -> str:
    """Distinguish non-US events from US events with no postal match."""
    if country != "USA":
        return ""
    return names.get(state.upper(), UNMAPPED)


def table(rows: list[Row], names: dict[str, str], counts: Counter[str]) -> bytes:
    """Preserve order and raw fields, and count scorable events separately."""
    lines: list[tuple[str, ...]] = []
    for row in rows:
        birth = expand(row["birthCountry"], row["birthState"], names)
        death = expand(row["deathCountry"], row["deathState"], names)
        for event, value in (("birth", birth), ("death", death)):
            if value == UNMAPPED:
                counts[event + " unmapped"] += 1
            elif value:
                counts[event + " scored"] += 1
        if birth and death and UNMAPPED not in {birth, death}:
            counts["paired"] += 1
            counts["same"] += birth == death
        lines.append(
            (
                row["playerID"],
                row["birthCountry"],
                row["deathCountry"],
                row["birthState"],
                row["deathState"],
                birth,
                death,
            )
        )
    return prepare.tsv(lines)


def write(directory: Path, rows: list[Row], names: dict[str, str]) -> None:
    """Check both pinned name tables and both new outputs before writing."""
    index = {row["playerID"]: row for row in rows}
    tables: dict[str, bytes] = {}
    for roster, expected in ROSTERS.items():
        data = (directory / roster).read_bytes()
        extra.verify(roster, data, expected)
        people = [index[line.partition("\t")[0]] for line in data.decode().splitlines()]
        counts: Counter[str] = Counter()
        filename = roster.replace("people.tsv", "states.tsv")
        payload = table(people, names, counts)
        extra.verify(filename, payload, OUTPUTS[filename])
        tables[filename] = payload
        print(filename, len(people), "records", dict(counts))
    for filename, payload in tables.items():
        path = directory / filename
        if not path.exists() or path.read_bytes() != payload:
            path.write_bytes(payload)
        print(OUTPUTS[filename], path)


def main() -> None:
    """Expand codes from the fixed SABR snapshot without consulting articles."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--appendix", type=Path, help="local USPS Appendix B HTML")
    args = parser.parse_args()
    path: Path | None = args.appendix
    names = abbreviations(path.read_bytes() if path is not None else download())
    rows = prepare.records(prepare.PRIVATE / "People.csv")
    write(prepare.PRIVATE, rows, names)


if __name__ == "__main__":
    main()
