"""Prepare article-disjoint WikiText-103 paragraphs for the scale tests."""

from __future__ import annotations

import hashlib
from importlib import import_module
from typing import TYPE_CHECKING

from ai.training.corpus.prepare import ROOT, fetch, number

if TYPE_CHECKING:
    from collections.abc import Iterator

BASE = "https://huggingface.co/datasets/Salesforce/wikitext/resolve/main/wikitext-103-raw-v1"
FILES = {
    "train": [
        (
            "train-00000-of-00002",
            "74da360f23826045b3e6ac6375411fdb15f003030aa74f2596ed08b857cb9212",
        ),
        (
            "train-00001-of-00002",
            "ba090ac30dbf5461e8dcbdd1a1b8e6f3cf9c2c756d64f0c1220450acd514f720",
        ),
    ],
    "dev": [
        (
            "validation-00000-of-00001",
            "204929b7ff9d6184953f867dedb860e40aa69c078fc1e54b3baaa8fb28511c4c",
        )
    ],
    "test": [
        (
            "test-00000-of-00001",
            "5f1bea067869d04849c0f975a2b29c4ff47d867f484f5010ea5e861eab246d91",
        )
    ],
}


def lines(part: str) -> Iterator[tuple[bool, str]]:
    """Only accept headings surrounded by empty rows. Some tables mimic titles."""
    duckdb = import_module("duckdb")
    previous_empty = True
    pending = ""
    for name, checksum in FILES[part]:
        path = fetch(BASE, f"{name}.parquet", checksum)
        cursor = duckdb.execute("select text from read_parquet(?)", [str(path)])
        while batch := cursor.fetchmany(4096):
            for (text,) in batch:
                if not isinstance(text, str):
                    raise TypeError("Expected a text column")
                line = " ".join(text.split())
                if pending:
                    yield not line, pending
                    pending = ""
                if previous_empty and line.startswith("= ") and line.endswith(" ="):
                    pending = line
                elif line:
                    yield False, line
                previous_empty = not line
    if pending:
        yield False, pending


def article_rows(part: str, titles: set[str]) -> Iterator[tuple[str, str]]:
    """Ignore subheadings and omit whole articles with earlier titles."""
    current_titles: set[str] = set()
    doc = ""
    serial = 0
    for heading, line in lines(part):
        if heading:
            if not line.startswith("= = "):
                title = line.casefold()
                current_titles.add(title)
                serial += 1
                doc = "" if title in titles else f"{part}{serial:05d}"
            continue
        if doc:
            yield doc, line
    titles.update(current_titles)


def prepare() -> None:
    """Use the publisher's own splits, deduplicating paragraphs across splits."""
    directory = ROOT / "wiki"
    directory.mkdir(exist_ok=True, parents=True)
    previous: set[bytes] = set()
    titles: set[str] = set()
    print("split articles paragraphs tokens removed masks")
    for part in FILES:
        documents: set[str] = set()
        rows = total = dropped = 0
        cases: list[str] = []
        current: set[bytes] = set()
        with (
            (directory / f"{part}.txt").open("w", encoding="utf-8") as body,
            (directory / f"{part}.ids").open("w", encoding="utf-8") as ids,
        ):
            for doc, line in article_rows(part, titles):
                documents.add(doc)
                digest = hashlib.sha256(line.casefold().encode()).digest()
                if digest in previous:
                    dropped += 1
                    continue
                current.add(digest)
                tokens = line.split()
                if part != "train" and len(tokens) >= 6:
                    options = [
                        i for i in range(1, len(tokens) - 1) if tokens[i].isalpha()
                    ]
                    if options:
                        index = options[number(f"{doc}/{rows}") % len(options)]
                        cases.append(f"{doc}\t{rows}\t{index}\t{line}\n")
                body.write(f"{line}\n")
                ids.write(f"{doc}\n")
                rows += 1
                total += len(tokens)
        if cases:
            (directory / f"{part}.tsv").write_text("".join(cases), encoding="utf-8")
        print(part, len(documents), rows, total, dropped, len(cases), flush=True)
        previous.update(current)


if __name__ == "__main__":
    prepare()
