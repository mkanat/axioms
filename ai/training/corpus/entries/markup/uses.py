"""Check which example texts and highlights appear literally in the English source."""

from __future__ import annotations

import bz2
import json
import re
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING
from xml.etree import ElementTree as ET  # ruff: ignore[suspicious-xml-etree-import] - pinned digest

from ai.training.corpus.entries.lookup import connect
from ai.training.corpus.entries.markup.replay import pieces
from ai.training.corpus.entries.markup.scan import BLOCK, archive
from ai.training.corpus.entries.prepare import DEST

if TYPE_CHECKING:
    from collections.abc import Iterator

OUTPUT = "uses.tsv"
EXAMPLE = re.compile(r"^#+:[ \t]*\{\{(?:ux|uxi|usex)\|en\|([^|{}\[\]<>]+)\}\}[ \t]*$")
type Key = tuple[int, int, int]


def literal(text: str) -> Iterator[tuple[int, str, int, int]]:
    """Keep a bare sentence with just one pair of bold markers."""
    english = False
    for i, line in enumerate(
        BLOCK.sub(lambda m: "<>" + "\n<>" * m[0].count("\n"), text).split("\n"), 1
    ):
        if line.startswith("==") and not line.startswith("==="):
            english = line.rstrip() == "==English=="
        elif english and (m := EXAMPLE.fullmatch(line)):
            fields = m[1].split("'''")
            if len(fields) == 3 and fields[1] and "''" not in "".join(fields):
                yield (
                    i,
                    "".join(fields),
                    len(fields[0]),
                    len(fields[0]) + len(fields[1]),
                )


def run() -> None:
    """Match exact spelling and text, then check reported highlight offsets separately."""
    available: dict[tuple[str, str], list[tuple[Key, str]]] = defaultdict(list)
    with connect() as db:
        for entry, sense, i, head, text, offsets in db.execute(
            """
            SELECT x.entry,x.sense,x.ordinal,e.head,x.text,x.offsets
            FROM examples AS x JOIN entries AS e ON x.entry=e.id
            WHERE x.kind='example'
            """
        ):
            available[(head, text)].append(((entry, sense, i), offsets))
    found: set[Key] = set()
    exact: set[Key] = set()
    with TemporaryDirectory(dir=DEST) as tmp:
        path = Path(tmp) / OUTPUT
        with (
            bz2.open(archive(DEST), "rb") as stream,
            path.open("w", encoding="ascii") as output,
        ):
            for page in pieces(stream):
                if not any(
                    m in page for m in (b"{{ux|en|", b"{{uxi|en|", b"{{usex|en|")
                ):
                    continue
                node = ET.fromstring(page)  # ruff: ignore[suspicious-xml-element-tree-usage] - pinned digest
                if node.findtext("ns") != "0":
                    continue
                title = node.findtext("title") or ""
                for line, text, start, stop in literal(
                    node.findtext("revision/text") or ""
                ):
                    for k, marks in available.get((title, text), []):
                        same = json.loads(marks) == [[start, stop]]
                        found.add(k)
                        exact.update([k] if same else [])
                        print(
                            *k,
                            node.findtext("id"),
                            node.findtext("revision/id"),
                            line,
                            start,
                            stop,
                            int(same),
                            sep="\t",
                            file=output,
                        )
        path.replace(DEST / OUTPUT)
    print("All labeled examples", sum(map(len, available.values())))
    print("Identical head and text", len(found), "same highlight", len(exact))


if __name__ == "__main__":
    run()
