"""Recover every recorded target directly from the archived XML by its line and field."""

from __future__ import annotations

import bz2
from typing import TYPE_CHECKING
from xml.etree import ElementTree as ET  # ruff: ignore[suspicious-xml-etree-import] - pinned digest

from ai.training.corpus.entries.markup.check import distance, index, reported
from ai.training.corpus.entries.markup.scan import archive, read
from ai.training.corpus.entries.prepare import DEST

if TYPE_CHECKING:
    from collections.abc import Iterator
    from io import BytesIO

    from ai.training.corpus.entries.markup.scan import Link


def pieces(stream: bz2.BZ2File | BytesIO) -> Iterator[bytes]:
    """Use the export's page delimiters independently of the main XML traversal."""
    carry = b""
    while chunk := stream.read(4 * 1024 * 1024):
        blocks = (carry + chunk).split(b"</page>")
        carry = blocks.pop()
        for block in blocks:
            if b"<page>" in block:
                yield b"<page>" + block.split(b"<page>", 1)[1] + b"</page>"
    if b"</mediawiki>" not in carry:
        raise ValueError("Incomplete export")


def confirm(link: Link, page: ET.Element) -> bool:
    """Verify the field and return whether the template contains only positional arguments."""
    if (
        page.findtext("ns") != "0"
        or page.findtext("title") != link.head
        or page.findtext("id") != str(link.page)
        or page.findtext("revision/id") != str(link.revision)
    ):
        raise ValueError(f"Wrong page or revision at {link.revision}")
    text = page.findtext("revision/text") or ""
    lines = text.split("\n")
    body = lines[link.line - 1].rstrip()
    prefix, separator, marker = body.partition(":")
    if (
        separator != ":"
        or not prefix
        or prefix.strip("#")
        or not marker.strip().startswith("{{")
        or not marker.endswith("}}")
    ):
        raise ValueError(f"Wrong template line at {link.revision}")
    if (
        not 0 < link.definition < link.line
        or not lines[link.definition - 1].startswith(prefix)
        or not any(line.rstrip() == "==English==" for line in lines[: link.definition])
    ):
        raise ValueError(f"Wrong definition at {link.revision}")
    fields = marker.strip()[2:-2].split("|")
    if (
        fields[:2] != [link.template, "en"]
        or link.argument < 2
        or fields[link.argument].strip() != link.target
    ):
        raise ValueError(f"Wrong target at {link.revision}")
    return "=" not in marker


def run() -> None:
    """Verify visits to each supporting page in export order."""
    links = read()
    current = next(links, None)
    count = pages = 0
    groups: dict[tuple[str, str], set[tuple[str, str]]] = {}
    with bz2.open(archive(DEST), "rb") as stream:
        for block in pieces(stream):
            if current is None:
                continue
            page = block.partition(b"<id>")[2].partition(b"</id>")[0]
            if str(current.page).encode() != page:
                continue
            node = ET.fromstring(block)  # ruff: ignore[suspicious-xml-element-tree-usage] - pinned digest
            pages += 1
            key = current.page
            while current is not None and current.page == key:
                if confirm(current, node) and current.target != current.head:
                    band = "early" if current.argument < 20 else "late"
                    groups.setdefault((current.kind, band), set()).add(
                        (current.head, current.target)
                    )
                count += 1
                current = next(links, None)
    if not count or current is not None:
        raise ValueError("Ledger did not match archived pages")
    print("Verified", count, "source fields on", pages, "pages")
    distance(groups, index(reported()))


if __name__ == "__main__":
    run()
