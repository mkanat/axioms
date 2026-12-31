"""Check the complete search traces against the prepared integer bags."""

from __future__ import annotations

import hashlib
import subprocess
from pathlib import Path

from ai.training.allpairs.recover.run import HERE, SCRATCH, build
from ai.training.completion.index import ROOT

WORK = SCRATCH / "check"


def verify(corpus: str, order: int) -> str:
    """Compare all key labels and the residual bag without reading row IDs."""
    label = f"{corpus}{order}"
    table = ROOT / corpus / "index/text"
    with table.open("rb") as source:
        digest = hashlib.file_digest(source, "sha256").hexdigest()
    if (
        f"{digest}  {table}"
        not in (HERE / f"{corpus}.sha256").read_text(encoding="ascii").splitlines()
    ):
        raise ValueError(f"Changed table for {label}")

    trace = WORK / f"{label}.trace"
    residual = WORK / f"{label}.rows"
    replay = WORK / f"{label}.check"
    with trace.open("wb") as out:
        report = subprocess.run(
            [WORK / "extend", table, str(order), residual, "--trace"],
            stderr=out,
            stdout=subprocess.PIPE,
            check=True,
        )
    if report.stdout != (HERE / f"{label}-keys.tsv").read_bytes():
        raise ValueError(f"Changed key summary for {label}")
    with trace.open("rb") as src:
        result = subprocess.run(
            [WORK / "replay", table, str(order), replay],
            stdin=src,
            stdout=subprocess.PIPE,
            check=True,
        )
    if residual.read_bytes() != replay.read_bytes():
        raise ValueError(f"Residual mismatch for {label}")
    return f"{label}\t{result.stdout.decode('ascii')}"


if __name__ == "__main__":
    build(WORK / "extend", program="extend.cpp")
    build(WORK / "replay", program="check/replay.cpp")
    expected = Path(__file__).with_name("results.tsv").read_bytes().decode("ascii")
    summary = "bag\torder2\tabsolute\trelative\tremoved_rows\tleft_rows\tleft_types\n"
    for name, k in (
        ("brown", 3),
        ("books", 3),
        ("wiki", 3),
        ("tatoeba", 4),
        ("tatoeba", 5),
    ):
        line = verify(name, k)
        print(line, end="", flush=True)
        summary += line
    if summary != expected:
        raise ValueError("Changed replay results")
