"""Find literal passage markup under numbered definitions without consulting predictions."""

from __future__ import annotations

import bz2
import json
import re
from typing import TYPE_CHECKING
from xml.etree import ElementTree as ET  # ruff: ignore[suspicious-xml-etree-import] - pinned digest

from ai.training.corpus.entries.lookup import connect
from ai.training.corpus.entries.markup.replay import pieces
from ai.training.corpus.entries.markup.scan import BLOCK, DEFINITION, archive
from ai.training.corpus.entries.markup.uses import EXAMPLE
from ai.training.corpus.entries.prepare import DEST
from ai.training.lexicon.examples.draw import OUT

if TYPE_CHECKING:
    from collections.abc import Iterator

QUOTE = re.compile(r"^#+\*[ \t]*\{\{quote-[a-z-]+\|en\|([^{}]+)\}\}[ \t]*$")


def passage(line: str) -> tuple[str, str] | None:
    """Accept one plain usage template or a literal passage field in a quotation."""
    if m := EXAMPLE.fullmatch(line):
        return "example", m[1]
    if m := QUOTE.fullmatch(line):
        fields = [x[8:] for x in m[1].split("|") if x.startswith("passage=")]
        if len(fields) == 1:
            return "quotation", fields[0]
    return None


def numbered(text: str) -> Iterator[tuple[int, int, str, str]]:
    """Return the definition and text line numbers, kind and literal marked passage."""
    original = text.split("\n")
    cleaned = BLOCK.sub(lambda m: "!" + "\n!" * m[0].count("\n"), text)
    english = False
    depth = prior = -1
    for i, line in enumerate(cleaned.split("\n"), 1):
        if line.startswith("=="):
            if not line.startswith("==="):
                english = line.rstrip() == "==English=="
            depth = prior = -1
        elif english and (m := DEFINITION.match(line)):
            depth = len(m[1])
            prior = i
        elif (
            english
            and line.startswith("#")
            and len(line) - len(line.lstrip("#")) == depth
            and line == original[i - 1]
            and (found := passage(line))
        ):
            kind, body = found
            yield prior, i, kind, body


def lookup() -> dict[bytes, dict[tuple[str, str], list[int]]]:
    """Query passages by source keys only. Preserve emphasis and case exactly."""
    wanted: dict[bytes, dict[tuple[str, str], list[int]]] = {}
    with connect() as db, (OUT / "answers.tsv").open(encoding="ascii") as f:
        for row in f:
            n, _, _, _, *keys = row.split()
            for i, key in enumerate(keys):
                args = tuple(map(int, key.split(",")))
                head, kind, text, offsets = db.execute(
                    """
                SELECT e.head, x.kind, x.text, x.offsets
                FROM examples AS x JOIN entries AS e ON e.id=x.entry
                WHERE x.entry=? AND x.sense=? AND x.ordinal=?
                """,
                    args,
                ).fetchone()
                ((a, b),) = json.loads(offsets)
                marked = text[:a] + "'''" + head + "'''" + text[b:]
                label = 4 * (int(n) - 1) + i + 1
                wanted.setdefault(head.encode("utf-8"), {}).setdefault(
                    (kind, marked), []
                ).append(label)
    return wanted


def audit() -> None:
    """Save archival references independently of which passages are expected to match."""
    wanted = lookup()
    found: set[int] = set()
    with (
        bz2.open(archive(DEST), "rb") as f,
        (OUT / "literal.tsv").open("w", encoding="ascii") as out,
    ):
        for raw in pieces(f):
            title = raw.partition(b"<title>")[2].partition(b"</title>")[0]
            if title not in wanted:
                continue
            page = ET.fromstring(raw)  # ruff: ignore[suspicious-xml-element-tree-usage] - pinned digest
            if page.findtext("ns") != "0" or page.findtext("title") != title.decode(
                "utf-8"
            ):
                continue
            for definition, line, kind, body in numbered(
                page.findtext("revision/text") or ""
            ):
                for label in wanted[title].get((kind, body), []):
                    print(
                        label,
                        page.findtext("id"),
                        page.findtext("revision/id"),
                        definition,
                        line,
                        sep="\t",
                        file=out,
                    )
                    found.add(label)
    print("passages matched in plain source", len(found))


if __name__ == "__main__":
    audit()
