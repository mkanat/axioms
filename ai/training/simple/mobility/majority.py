"""Give the continuation study proposals with more evidence for a change than a copy."""

from __future__ import annotations

import argparse
import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.simple.mobility.positions import (
    FILES,
    METHODS,
    RECORD,
    Support,
    addresses,
    entries,
)
from ai.training.simple.mobility.train import OUT

if TYPE_CHECKING:
    from collections.abc import Iterator


def joint_records(path: Path) -> Iterator[tuple[int, int, int, Support]]:
    """Read just the joint ballots in the full ledger."""
    start = 3 + 5 * METHODS.index("joint")
    with path.open("rb") as led:
        while block := led.read(RECORD.size * 4096):
            for c in RECORD.iter_unpack(block):
                yield c[0], c[1], c[2], Support(*c[start : start + 5])


def export(path: Path, dictionary: Path) -> Path:
    """Keep position labels and four joint evidence counts for each proposed change."""
    lexicon = entries(dictionary)
    target = path.with_suffix(".majority.tsv")
    total = accepted = strong = 0
    with TemporaryDirectory(dir=path.parent) as tmp:
        stage = Path(tmp) / "selection"
        with stage.open("w", encoding="utf-8") as out:
            for k, page, i, support in joint_records(path):
                total += 1
                if support.y <= support.x:
                    continue
                accepted += 1
                strong += support.y >= 2 and 2 * support.y > support.total
                e = lexicon[k]
                print(
                    page,
                    i,
                    " ".join(e.x),
                    " ".join(e.y),
                    support.depth,
                    support.y,
                    support.x,
                    support.total,
                    sep="\t",
                    file=out,
                )
        stage.replace(target)
    with target.open("rb") as output:
        digest = hashlib.file_digest(output, "sha256").hexdigest()
    target.with_suffix(".sha256").write_text(f"{digest}  {target}\n", encoding="utf-8")
    print(
        target,
        total,
        "trials",
        accepted,
        "conditional",
        strong,
        "absolute with support ≥2",
        flush=True,
    )
    return target


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=FILES)
    parser.add_argument("--different", action="store_true")
    args = parser.parse_args()
    _, ledger = addresses(args.split, different=args.different)
    export(ledger, OUT / "exchanges.tsv")
