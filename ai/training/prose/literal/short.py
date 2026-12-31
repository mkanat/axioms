"""Export the Short One controls as full replies only where the base changes."""

from __future__ import annotations

import argparse
import tempfile
from pathlib import Path
from struct import Struct

from ai.training.completion.index import ROOT
from ai.training.prose.literal.audit import HORIZON
from ai.training.prose.literal.check_scores import reply
from ai.training.prose.literal.repeated import view

ENTRY = Struct("<7I")


def export(
    train: memoryview[int],
    before: memoryview[int],
    after: memoryview[int],
    target: Path,
    depth: int,
) -> int:
    """Verify support and the requested horizon before exporting a change."""
    changed = 0
    with target.open("wb") as out:
        for i, (p, q) in enumerate(zip(before, after, strict=True)):
            if p != q:
                words = reply(train, q)
                if not p or not q or words[:depth] == reply(train, p)[:depth]:
                    raise ValueError(("Inconsistent shorter order", i, p, q))
                out.write(ENTRY.pack(i, *words, *([0] * (HORIZON - len(words)))))
                changed += 1
    return changed


def run(base: Path, split: str) -> None:
    """Use only the two blinded ledgers, plus the original training positions."""
    out = base / "prose" / "literal"
    train = view(base / "links" / "index" / "text")
    one = view(out / f"{split}.one")
    ties = view(out / f"{split}.ties")
    if len(one) % 8 or len(ties) % 6:
        raise ValueError("Invalid table sizes")
    with tempfile.TemporaryDirectory(dir=out) as temp:
        folder = Path(temp)
        n = export(train, one[5::8], ties[1::6], folder / "short_next", 1)
        m = export(train, one[3::8], ties[0::6], folder / "short_six", HORIZON)
        for name in ("short_next", "short_six"):
            (folder / name).replace(out / f"{split}.{name}")
        print(n, "first positions changed and", m, "whole replies changed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    run(ROOT / "prose" / "pilot" if args.pilot else ROOT, args.split)
