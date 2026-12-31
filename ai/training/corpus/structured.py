"""Fetch the English leads from Wikimedia Enterprise's 13 May 2026 release.

Run with DuckDB 1.4.4 to reproduce the Parquet serialization. Manifest columns
are the SHA-256 of the output, the SHA-256 of the concatenated binary range
digests in request order, the full source's LFS SHA-256, its size and its name.
"""

from __future__ import annotations

import argparse
import hashlib
import time
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from http.client import HTTPException, HTTPSConnection
from importlib import import_module
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import NamedTuple
from urllib.parse import urlsplit

from ai.training.corpus.prepare import ROOT

COMMIT = "693ec78d0facb1bda16ed3356728f184cf2c4c83"
BASE = f"/datasets/wikimedia/structured-wikipedia/resolve/{COMMIT}/enwiki/data"
MANIFEST = Path(__file__).with_suffix(".sha256")
DEST = ROOT / "raw" / "structured"
SHARDS = 86


class Shard(NamedTuple):
    """Describe a pinned English shard and the local projection of its rows."""

    output: str
    ranges: str
    source: str
    size: int
    name: str


def resolve(shard: Shard) -> tuple[str, str]:
    """Resolve one pinned source to a temporary HTTPS URL shared by its ranges."""
    with closing(HTTPSConnection("huggingface.co", timeout=45)) as conn:
        conn.request("HEAD", f"{BASE}/{shard.name}")
        reply = conn.getresponse()
        if (
            reply.status != 302
            or reply.getheader("X-Repo-Commit") != COMMIT
            or reply.getheader("X-Linked-ETag") != f'"{shard.source}"'
            or reply.getheader("X-Linked-Size") != str(shard.size)
        ):
            raise OSError(f"Could not verify {shard.name}, HTTP {reply.status}")
        loc = urlsplit(reply.getheader("Location", ""))
    if (
        loc.scheme != "https"
        or not loc.hostname
        or not loc.hostname.endswith((".hf.co", ".huggingface.co"))
    ):
        raise ValueError(f"Invalid download location for {shard.name}")
    return loc.hostname, f"{loc.path}?{loc.query}"


def read_range(
    conn: HTTPSConnection, url: str, size: int, start: int, stop: int
) -> bytes:
    """Verify each half-open range before placing it in a sparse file."""
    if not 0 <= start < stop <= size:
        raise ValueError(f"Invalid byte range [{start}, {stop})")
    span = f"{start}-{stop - 1}"

    def request() -> bytes:
        conn.request("GET", url, headers={"Range": f"bytes={span}"})
        reply = conn.getresponse()
        if (
            reply.status != 206
            or reply.getheader("Content-Range") != f"bytes {span}/{size}"
        ):
            raise OSError(f"Invalid range response for {span}, HTTP {reply.status}")
        data = reply.read()
        if len(data) != stop - start:
            raise OSError(f"Incomplete range {span}")
        return data

    for trial in range(3):
        try:
            return request()
        except (HTTPException, OSError):
            conn.close()
            time.sleep(2**trial)
    return request()


def offsets(path: Path) -> list[tuple[int, int, int, int]]:
    """Locate two contiguous byte ranges per row group from the Parquet footer."""
    # Read through the title in one request, then just the revision ID.
    # The intervening sections, references and tables take most of the space.
    with import_module("duckdb").connect(config={"threads": 1}) as db:
        rows: list[tuple[int, int, int, int]] = db.execute(
            """
            WITH chunks AS (
                SELECT row_group_id, path_in_schema AS field,
                       coalesce(dictionary_page_offset, data_page_offset) AS pos,
                       total_compressed_size AS bytes
                FROM parquet_metadata(?)
                WHERE path_in_schema IN ('abstract', 'identifier', 'name', 'version, identifier')
            )
            SELECT if(row_group_id = 0, 0, min(pos)),
                   max(pos + bytes) FILTER (field <> 'version, identifier'),
                   min(pos) FILTER (field = 'version, identifier'),
                   max(pos + bytes) FILTER (field = 'version, identifier')
            FROM chunks GROUP BY row_group_id ORDER BY row_group_id
            """,
            [str(path)],
        ).fetchall()
    return rows


def fetch(shard: Shard, path: Path) -> None:
    """Read the footer first and fetch the article fields in physical row order."""
    host, url = resolve(shard)
    digest = hashlib.sha256()
    with closing(HTTPSConnection(host, timeout=45)) as conn, path.open("w+b") as file:

        def copy(start: int, stop: int) -> bytes:
            data = read_range(conn, url, shard.size, start, stop)
            digest.update(hashlib.sha256(data).digest())
            file.seek(start)
            file.write(data)
            return data

        # The last eight bytes give the footer size and Parquet magic. Most
        # footers fit the first request. Three need a second, smaller range.
        pos = shard.size - 2**21
        footer = copy(pos, shard.size)
        if footer[-4:] != b"PAR1":
            raise ValueError(f"Invalid trailer in {shard.name}")
        start = shard.size - 8 - int.from_bytes(footer[-8:-4], "little")
        if start < pos:
            copy(start, pos)
        file.seek(0)
        file.write(b"PAR1")
        file.flush()
        for begin, end, rev_begin, rev_end in offsets(path):
            copy(begin, end)
            copy(rev_begin, rev_end)
    if digest.hexdigest() != shard.ranges:
        raise ValueError(f"Unexpected source ranges in {shard.name}")


def verify(path: Path, shard: Shard) -> None:
    """Validate previously cached and newly generated shards identically."""
    with path.open("rb") as file:
        if hashlib.file_digest(file, "sha256").hexdigest() != shard.output:
            raise ValueError(f"Unexpected output in {path}. Check the DuckDB version.")


def project(shard: Shard) -> Path:
    """Keep the four source fields and all revisions, including null abstracts."""
    index = int(shard.name.removesuffix(".parquet").rsplit("_", 1)[1])
    target = DEST / f"train-{index:05d}-of-{SHARDS:05d}.parquet"
    if target.exists():
        verify(target, shard)
        return target
    with TemporaryDirectory(dir=DEST) as work:
        raw = Path(work) / shard.name
        output = Path(work) / target.name
        fetch(shard, raw)
        with import_module("duckdb").connect(config={"threads": 1}) as db:
            db.execute(
                """
                COPY (
                    SELECT identifier::VARCHAR AS id, name AS title, abstract AS text,
                           version.identifier AS revision
                    FROM read_parquet($1, file_row_number=true)
                    ORDER BY file_row_number
                ) TO $2 (FORMAT PARQUET, COMPRESSION ZSTD)
                """,
                [str(raw), str(output)],
            )
        verify(output, shard)
        output.replace(target)
    print(target.name, flush=True)
    return target


def main() -> None:
    """Download and verify all 86 English shards."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()
    shards: list[Shard] = []
    for line in MANIFEST.read_text(encoding="utf-8").splitlines():
        out, ranges, source, size, name = line.split()
        shards.append(Shard(out, ranges, source, int(size), name))
    expected = [f"enwiki_namespace_0_{i}.parquet" for i in range(SHARDS)]
    if [shard.name for shard in shards] != expected:
        raise ValueError(f"Expected all {SHARDS} English shards in source order")
    DEST.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        files = list(pool.map(project, shards))
    print(len(files), "verified English shards")


if __name__ == "__main__":
    main()
