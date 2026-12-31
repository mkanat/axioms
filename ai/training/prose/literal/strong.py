"""Publish the development choices, then apply them to sealed ledgers only."""

from __future__ import annotations

import argparse
import csv
import subprocess
import tempfile
from pathlib import Path

from ai.training.completion.index import ROOT
from ai.training.prose.literal.confirm import tool
from ai.training.prose.literal.write import HERE


def choose(path: Path) -> str:
    """Take the most exact hits, breaking ties by the fixed order in choose.hpp."""
    with path.open(encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f, delimiter="\t") if r["scope"] == "all"]
    if len(rows) != 32 or len({r["rule"] for r in rows}) != 32:
        raise ValueError("Expected all declared choices")
    declarations = []
    for target in ("next", "six"):
        best = max(rows, key=lambda r: int(r[target]))
        if not best["rule"].isidentifier():
            raise ValueError("Bad rule name")
        declarations.append(f"inline constexpr Rule chosen_{target} = {best['rule']};")
    return "\n".join(
        [
            "// Frozen from development counts by strong.py.",
            "#pragma once",
            '#include "choose.hpp"',
            "",
            "namespace literal::study {",
            *declarations,
            "} // namespace literal::study",
            "",
        ]
    )


def run(split: str, *, freeze: bool) -> None:
    """Use only development totals to choose rules, then only claims to export."""
    target = HERE / "selected.hpp"
    out = ROOT / "prose" / "literal"
    if freeze:
        if split != "dev":
            raise ValueError("Selection requires development")
        body = choose(out / "dev.totals.tsv")
        if target.exists() and target.read_text(encoding="utf-8") != body:
            raise ValueError("Selection already frozen")
        if not target.exists():
            target.write_text(body, encoding="utf-8")
    if split == "dev" and target.read_text(encoding="utf-8") != choose(
        out / "dev.totals.tsv"
    ):
        raise ValueError("Choice disagrees with development")
    with tempfile.TemporaryDirectory(dir=out) as temp:
        folder = Path(temp)
        subprocess.run([tool(folder, "strong"), ROOT, split, folder], check=True)
        for name in ("strong_next", "strong_six"):
            (folder / name).replace(out / f"{split}.{name}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("--freeze", action="store_true")
    args = parser.parse_args()
    run(args.split, freeze=args.freeze)
