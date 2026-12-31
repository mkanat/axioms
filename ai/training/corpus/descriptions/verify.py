"""Independently rejoin every original revision to its prepared article ordinal."""

from __future__ import annotations

import argparse
from importlib import import_module
from itertools import groupby
from typing import TYPE_CHECKING

from ai.training.corpus.descriptions.build import exclusions
from ai.training.corpus.descriptions.lookup import DEST, Introductions, RawDescriptions
from ai.training.corpus.encyclopedia import SPLITS
from ai.training.corpus.links.fetch import RAW, shards
from ai.training.corpus.links.lookup import Paragraphs
from ai.training.corpus.pg19 import TOKEN

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.corpus.links.lookup import Page


def source(pages: Paragraphs) -> Iterator[tuple[Page, str | None, str | None]]:
    """Join on all three keys and reject missing, extra or duplicate matches."""
    files = shards()
    config = {
        "threads": "1",
        "memory_limit": "400MB",
        "temp_directory": str(DEST / "audit-duck"),
    }
    with import_module("duckdb").connect(config=config) as db:
        stream = (pages.page(i) for i in range(pages.page_count))
        for n, part in groupby(stream, lambda page: page.shard):
            records = list(part)
            answer: list[tuple[int, str | None, str | None]] = db.execute(
                """
                SELECT p.file_row_number, p.main_entity.identifier, p.description
                FROM read_parquet(?, file_row_number=true) p
                JOIN (SELECT unnest(?) AS id, unnest(?) AS rev, unnest(?) AS n) wanted
                  ON p.identifier=wanted.id AND p.version.identifier=wanted.rev
                  AND p.file_row_number=wanted.n
                ORDER BY p.file_row_number
            """,
                [
                    str(RAW / files[n].name),
                    [r.page for r in records],
                    [r.revision for r in records],
                    [r.source_row for r in records],
                ],
            ).fetchall()
            for page, (number, entity, description) in zip(
                records, answer, strict=True
            ):
                if page.source_row != number:
                    raise ValueError(f"Missing row in shard {n}")
                yield page, entity, description


def expected(text: str | None) -> str:
    """Apply the published token rules without using the preparation routine."""
    raw = (text or "").replace("\u2018", "'").replace("\u2019", "'")
    return " ".join(match[0] for match in TOKEN.finditer(raw))


def verify(split: str) -> None:
    """Check both byte-offset readers, coverage, blanking and provenance."""
    protected = exclusions(split)
    with (
        Paragraphs(split) as paragraphs,
        RawDescriptions(split) as short,
        Introductions(split) as first,
        (DEST / f"{split}.meta").open(encoding="utf-8") as metadata,
    ):
        if paragraphs.page_count != len(short) or len(first) != len(short):
            raise ValueError("Inconsistent page counts")
        for ordinal, line, (page, key, raw) in zip(
            range(len(short)), metadata, source(paragraphs), strict=True
        ):
            label = expected(raw)
            lead = paragraphs.text(page.first) if page.first < page.stop else ""
            if key in protected:
                status = "held"
                lead = label = ""
            elif label:
                status = "present"
            elif raw is None:
                status = "null"
            else:
                status = "empty"
            if (
                line != f"{page.page}\t{page.revision}\t{key or '-'}\t{status}\n"
                or label != short.text(ordinal)
                or lead != first.text(ordinal)
            ):
                raise ValueError(f"{split} row {ordinal} differs")
            if (ordinal + 1) % 1_000_000 == 0:
                print(split, ordinal + 1, flush=True)
        print(split, len(short), "verified", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=SPLITS)
    verify(parser.parse_args().split)
