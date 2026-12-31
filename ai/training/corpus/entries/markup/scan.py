"""Check explicit editor templates in the same Wiktionary release."""

from __future__ import annotations

import bz2
import re
import subprocess
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple
from xml.etree import ElementTree as ET  # ruff: ignore[suspicious-xml-etree-import] - pinned digest

from ai.training.corpus.entries.prepare import DEST, digest

if TYPE_CHECKING:
    from collections.abc import Iterator
    from io import BytesIO

FILE = "enwiktionary-20261001-pages-articles.xml.bz2"
URL = "https://dumps.wikimedia.org/enwiktionary/20261001/" + FILE
SIZE = 1_647_823_823
HASH = "37e414002bdf72ccf6518b83116ec36df36af4aabbf4477d49871849b737de42"
OUTPUT = "direct.tsv"
FLAGS = {
    "syn": "synonyms",
    "synonyms": "synonyms",
    "ant": "antonyms",
    "antonyms": "antonyms",
    "parasynonyms": "near",
    "par": "near",
    "parasyn": "near",
    "nearsyn": "near",
    "near-syn": "near",
}
TEMPLATE = re.compile(r"^(#+):[ \t]*\{\{([a-z-]+)\|en\|([^{}\[\]]+)\}\}[ \t]*$")
INVALID = re.compile(r"[#:=<>;\t\r\n]")
DEFINITION = re.compile(r"^(#+)(?![#*:])[ \t]*\S")
BLOCK = re.compile(
    r"<!--.*?(?:-->|\Z)|<(nowiki|pre|syntaxhighlight|source|code|ref)\b"
    r"[^>]*?(?:/\s*>|>.*?(?:</\1\s*>|\Z))",
    re.IGNORECASE | re.DOTALL,
)
NS = "{http://www.mediawiki.org/xml/export-0.11/}"


class Page(NamedTuple):
    """One page in the main namespace with its revision text."""

    title: str
    page: int
    revision: int
    text: str


class Link(NamedTuple):
    """A literal template argument, with line numbers within the source revision."""

    head: str
    target: str
    kind: str
    page: int
    revision: int
    definition: int
    line: int
    argument: int
    template: str


def archive(root: Path) -> Path:
    """Resume a transfer and verify the compressed source before parsing XML."""
    root.mkdir(parents=True, exist_ok=True)
    path = root / FILE
    stage = path if path.exists() else path.with_suffix(".bz2.part")
    if not path.exists() and (not stage.exists() or stage.stat().st_size < SIZE):
        subprocess.run(
            [
                "curl",
                "-fsSL",
                "--retry",
                "3",
                "--continue-at",
                "-",
                "--output",
                stage,
                URL,
            ],
            check=True,
        )
    if stage.stat().st_size != SIZE or digest(stage) != HASH:
        raise ValueError("Unexpected source archive")
    if stage != path:
        stage.replace(path)
    return path


def pages(stream: bz2.BZ2File | BytesIO) -> Iterator[Page]:
    """Read only main-namespace pages from a checked current-version export."""
    parser = ET.iterparse(stream, events=("start", "end"))  # ruff: ignore[suspicious-xml-element-tree-usage] - pinned digest
    _, root = next(parser)
    if root.tag != NS + "mediawiki":
        raise ValueError("Unknown export format")
    for event, node in parser:
        if event != "end" or node.tag != NS + "page":
            continue
        if node.findtext(NS + "ns") == "0":
            revisions = node.findall(NS + "revision")
            if len(revisions) != 1:
                raise ValueError("Missing or multiple revisions")
            r = revisions[0]
            page = int(node.findtext(NS + "id") or "")
            rev = int(r.findtext(NS + "id") or "")
            yield Page(
                node.findtext(NS + "title") or "",
                page,
                rev,
                r.findtext(NS + "text") or "",
            )
        root.clear()


def literal(page: Page) -> Iterator[Link]:
    """Collect plain positional terms under the most recent same-depth definition."""
    if "|en|" not in page.text or "==English==" not in page.text:
        return
    # Preserve line numbers and compare to the original. Reject all terms on
    # a template line touched by a comment, reference or verbatim region.
    text = BLOCK.sub(lambda m: "!" + "\n!" * m[0].count("\n"), page.text)
    original = page.text.split("\n")
    english = False
    depth = previous = -1
    for i, line in enumerate(text.split("\n"), 1):
        if line.startswith("=="):
            header = line.rstrip()
            if not header.startswith("==="):
                english = header == "==English=="
            depth = previous = -1
            continue
        if not english or not line.startswith("#"):
            continue
        if match := DEFINITION.match(line):
            depth = len(match[1])
            previous = i
            continue
        if line != original[i - 1]:
            continue
        link = TEMPLATE.fullmatch(line)
        if not link or len(link[1]) != depth or link[2] not in FLAGS:
            continue
        name = link[2]
        for arg, item in enumerate(link[3].split("|"), 2):
            target = item.strip()
            if target in {"", "-", ","} or INVALID.search(target):
                continue
            yield Link(
                page.title,
                target,
                FLAGS[name],
                page.page,
                page.revision,
                previous,
                i,
                arg,
                name,
            )


def read(root: Path = DEST) -> Iterator[Link]:
    """Read the local ledger in original page order."""
    with (root / OUTPUT).open(encoding="utf-8") as file:
        for line in file:
            head, target, kind, page, rev, definition, row, arg, name = line.rstrip(
                "\n"
            ).split("\t")
            yield Link(
                head,
                target,
                kind,
                int(page),
                int(rev),
                int(definition),
                int(row),
                int(arg),
                name,
            )


def run(root: Path = DEST) -> None:
    """Write observations independently of extractor labels and any book predictions."""
    source = archive(root)
    counts: Counter[str] = Counter()
    with TemporaryDirectory(dir=root) as tmp:
        path = Path(tmp) / OUTPUT
        with bz2.open(source, "rb") as stream, path.open("w", encoding="utf-8") as out:
            for p in pages(stream):
                counts["pages"] += 1
                if not p.title or "\t" in p.title:
                    raise ValueError(f"Invalid source title on page {p.page}")
                for link in literal(p):
                    counts[link.template] += 1
                    print(*link, sep="\t", file=out)
                if not counts["pages"] % 1_000_000:
                    print(counts, flush=True)
        if not counts["syn"] or not counts["ant"]:
            raise ValueError("Missing expected source templates")
        path.replace(root / OUTPUT)
    print(counts)


if __name__ == "__main__":
    run()
