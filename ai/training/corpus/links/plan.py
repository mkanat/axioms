"""Locate the exact abstract cohort inside the full English release."""

from __future__ import annotations

import hashlib
import json
from collections import Counter
from contextlib import ExitStack
from importlib import import_module
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.corpus import abstracts, encyclopedia
from ai.training.corpus.links.fetch import DEST, RAW, check, shards
from ai.training.corpus.links.parse import CONTROL

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.corpus.structured import Shard

SPLITS = encyclopedia.SPLITS
PLANS = DEST / "plan"
PARTS = DEST / "parts"
MANIFEST = Path(encyclopedia.__file__).with_name("prepared.sha256")


def verify_ids(source: Path, reference: Path | None = None) -> None:
    """Require all three split ID streams to match the pinned preparation."""
    hashes = {
        Path(name): digest
        for digest, name in (
            line.split() for line in MANIFEST.read_text(encoding="utf-8").splitlines()
        )
    }
    for part in SPLITS:
        path = source / f"{part}.ids"
        with path.open("rb") as stream:
            if (
                hashlib.file_digest(stream, "sha256").hexdigest()
                != hashes[(reference or source) / path.name]
            ):
                raise ValueError(f"Unrecognized cohort {path}")


def config() -> dict[str, str]:
    """Keep all DuckDB working files in the ignored corpus directory."""
    return {
        "threads": "1",
        "memory_limit": "850MB",
        "temp_directory": str(DEST / "duck"),
    }


def superseded(files: list[Shard]) -> list[set[int]]:
    """As in abstracts.py, highest revision wins. Break ties in physical order."""
    for file in files:
        check(RAW / file.name, file)
    result = [set[int]() for _ in files]
    options = config() | {"memory_limit": "2600MB", "threads": "4"}
    with import_module("duckdb").connect(config=options) as db:
        db.execute(
            """
            WITH revisions AS (
                SELECT identifier, version.identifier AS rev, file_row_number AS n,
                       regexp_extract(filename, '_([0-9]+)[.]parquet$', 1)::INT AS shard
                FROM read_parquet(?, file_row_number=true, filename=true)
            )
            SELECT shard, n FROM revisions
            QUALIFY row_number() OVER (PARTITION BY identifier ORDER BY rev DESC, shard, n) > 1
            """,
            [[str(RAW / file.name) for file in files]],
        )
        rows: list[tuple[int, int]] = db.fetchall()
        for i, n in rows:
            result[i].add(n)
    return result


def pages(
    i: int, file: Shard, skip: set[int]
) -> Iterator[tuple[int, str, int, str, str, str | None]]:
    """Read the original article title and URL for attribution and exact lookup."""
    with import_module("duckdb").connect(config=config()) as db:
        db.execute(
            """
            SELECT file_row_number, identifier, version.identifier, name, url, abstract
            FROM read_parquet(?, file_row_number=true)
            """,
            [str(RAW / file.name)],
        )
        expected = 0
        while block := db.fetchmany(1000):
            for n, page, revision, title, url, abstract in block:
                if n != expected:
                    raise ValueError(f"Out of order at {i} row {n}")
                expected += 1
                if n in skip:
                    continue
                if (
                    not page
                    or not revision
                    or not title
                    or not url
                    or CONTROL.search(title + url)
                ):
                    raise ValueError(f"Incomplete provenance at {i} row {n}")
                yield n, str(page), revision, title, url, abstract


def first(abstract: str | None, seen: set[bytes]) -> bool:
    """Mirror the case-folded abstract exclusion in encyclopedia.prepare."""
    lead = encyclopedia.tokenize(abstract or "")
    if not lead:
        return False
    key = hashlib.sha256(lead.casefold().encode()).digest()
    if key in seen:
        return False
    seen.add(key)
    return True


def select(stage: Path) -> None:
    """Keep exactly the selected pages in each split, including any without prose."""
    seen: set[bytes] = set()
    files = shards()
    skip = superseded(files)
    counts: Counter[str] = Counter()
    counts["superseded"] = sum(map(len, skip))
    print(counts, flush=True)
    with ExitStack() as stack:
        names = stack.enter_context((stage / "titles.tsv").open("w", encoding="utf-8"))
        parts = {
            part: stack.enter_context(
                (stage / f"{part}.ids").open("w", encoding="utf-8")
            )
            for part in SPLITS
        }
        for i, file in enumerate(files):
            with (stage / f"{i}.tsv").open("w", encoding="utf-8") as out:
                for n, page, revision, title, url, abstract in pages(i, file, skip[i]):
                    # The full title directory is confined to the label-building step.
                    names.write(f"{page}\t{title}\n")
                    part = encyclopedia.split(page)
                    if not first(abstract, seen):
                        counts["outside_cohort"] += 1
                        continue
                    out.write(f"{n}\t{part}\t{page}\t{revision}\t{title}\t{url}\n")
                    parts[part].write(page + "\n")
                    counts[part] += 1
            print(i, dict(counts), flush=True)
    verify_ids(stage, abstracts.DEST)
    (stage / "counts.json").write_text(
        json.dumps(counts, sort_keys=True) + "\n", encoding="utf-8"
    )


def plan() -> None:
    """Publish only a complete reconstruction of the frozen ID streams."""
    PLANS.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=PLANS) as tmp:
        stage = Path(tmp)
        select(stage)
        for path in stage.iterdir():
            path.replace(PLANS / path.name)


if __name__ == "__main__":
    plan()
