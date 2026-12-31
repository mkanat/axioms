"""Count ambiguity by literal width across all openings and the screened subset."""

from __future__ import annotations

import argparse
import csv
import subprocess
import tempfile
from pathlib import Path

from ai.training.completion.index import ROOT
from ai.training.prose.literal.confirm import tool


def verify(path: Path) -> None:
    """Check the two disjoint descriptions of repeated occurrences."""
    with path.open(encoding="utf-8") as f:
        cells = {
            (r["scope"], r["rule"], r["width"]): {
                k: int(v) for k, v in r.items() if k not in {"scope", "rule", "width"}
            }
            for r in csv.DictReader(f, delimiter="\t")
        }
    for scope in ("all", "clear"):
        for rule in ("one", "three"):
            summary = cells[(scope, rule, "all")]
            refused = cells[(scope, rule, "0")]["n"]
            same = [
                r
                for (s, b, w), r in cells.items()
                if s == scope and b == rule and w != "all"
            ]
            for k, v in summary.items():
                reduce = max if k == "maximum" else sum
                if v != reduce(r[k] for r in same):
                    raise ValueError(("Inconsistent total", scope, rule, k))
            for name in ("first", "whole"):
                n = sum(summary[f"{name}_{kind}"] for kind in ("same", "unique", "tie"))
                if n + refused + summary["single"] != summary["n"]:
                    raise ValueError("Inconsistent availability")


def run(root: Path, split: str) -> None:
    """Publish only after the totals reproduce the grouped counts."""
    out = root / "prose" / "literal"
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        folder = Path(tmp)
        path = folder / "widths.tsv"
        with path.open("w", encoding="utf-8") as f:
            subprocess.run([tool(folder, "widths"), root, split], stdout=f, check=True)
        verify(path)
        path.replace(out / f"{split}.widths.tsv")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    run(ROOT / "prose" / "pilot" if args.pilot else ROOT, args.split)
