"""Download the full, pinned English files used by the abstract projection."""

from __future__ import annotations

import argparse
import hashlib
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.corpus.prepare import ROOT
from ai.training.corpus.structured import BASE, MANIFEST, SHARDS, Shard

RAW = ROOT / "raw" / "links"
DEST = ROOT / "links"


def shards() -> list[Shard]:
    """Read the existing full-source digests in numerical shard order."""
    result: list[Shard] = []
    for row in MANIFEST.read_text(encoding="utf-8").splitlines():
        output, ranges, source, size, name = row.split()
        if name != f"enwiki_namespace_0_{len(result)}.parquet":
            raise ValueError(f"Unexpected file name {name}")
        result.append(Shard(output, ranges, source, int(size), name))
    if len(result) != SHARDS:
        raise ValueError("Incomplete manifest")
    return result


def check(path: Path, shard: Shard) -> None:
    """Require size and digest agreement before using a cached or new file."""
    with path.open("rb") as stream:
        if (
            path.stat().st_size != shard.size
            or hashlib.file_digest(stream, "sha256").hexdigest() != shard.source
        ):
            raise ValueError(f"Corrupt source {path}")


def download(shard: Shard) -> None:
    """Replace the temporary file only after full SHA-256 verification."""
    target = RAW / shard.name
    if target.exists():
        check(target, shard)
    else:
        with TemporaryDirectory(dir=RAW) as tmp:
            stage = Path(tmp) / shard.name
            subprocess.run(
                [
                    "curl",
                    "-fsSL",
                    "--proto",
                    "=https",
                    "--connect-timeout",
                    "45",
                    "--speed-limit",
                    "1000",
                    "--speed-time",
                    "90",
                    "--retry",
                    "5",
                    "--retry-all-errors",
                    "--remove-on-error",
                    "--max-filesize",
                    str(shard.size),
                    f"https://huggingface.co{BASE}/{shard.name}",
                    "-o",
                    stage,
                ],
                check=True,
            )
            check(stage, shard)
            stage.replace(target)
    print(shard.name, shard.size, "verified", flush=True)


def main() -> None:
    """Verify all 86 existing shards and fetch any missing ones."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", default=3, type=int)
    args = parser.parse_args()
    RAW.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        list(pool.map(download, shards()))


if __name__ == "__main__":
    main()
