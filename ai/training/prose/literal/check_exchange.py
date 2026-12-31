"""Recover selected scores from the sparse exchanges with the shared prose scorer."""

from __future__ import annotations

import argparse
import csv
import io
import subprocess
import tempfile
from pathlib import Path

from ai.training.completion.index import ROOT
from ai.training.prose.literal.write import HERE


def verify(exe: Path, root: Path, split: str, suffix: str, rule: str) -> None:
    """Compare every horizon in each common panel of the two scorers."""
    out = root / "prose" / "literal"
    claims = out / f"{split}.{suffix}"
    base = "one_col" if suffix.endswith("_next") else "one"
    status = subprocess.run(
        [exe, root, split, base, "file", claims],
        capture_output=True,
        text=True,
        check=True,
    )
    seen = {
        row["group"]: row
        for row in csv.DictReader(io.StringIO(status.stdout), delimiter=" ")
    }
    with (out / f"{split}.totals.tsv").open(encoding="utf-8") as source:
        totals = {
            (r["scope"], r["rule"]): r for r in csv.DictReader(source, delimiter="\t")
        }
    for group in ("all", "clear"):
        data = seen[group]
        for side, name in (("base", base), ("trial", rule)):
            expected = totals[(group, name)]
            for k in ("n", "n2", "n3", "n6"):
                if data[k] != expected[k]:
                    raise ValueError(("Denominator", group, k, data[k], expected[k]))
            for a, b in (
                ("1", "next"),
                ("2", "two"),
                ("3", "three"),
                ("6", "six"),
                ("_full", "full"),
            ):
                if data[side + a] != expected[b]:
                    raise ValueError((group, name, b, data[side + a], expected[b]))
        print(split, group, base, "to", rule, "matches all counts")


def run(split: str, *, pilot: bool) -> None:
    """Use the original prose scorer without writing any outcomes into its tables."""
    root = ROOT / "prose" / "pilot" if pilot else ROOT
    with tempfile.TemporaryDirectory(dir=root / "prose" / "literal") as folder:
        exe = Path(folder) / "score"
        subprocess.run(
            [
                "g++",
                "-std=c++20",
                "-Wall",
                "-Wextra",
                "-Werror",
                "-pthread",
                "-O3",
                HERE.parent / "score.cpp",
                "-o",
                exe,
            ],
            check=True,
        )
        verify(exe, root, split, "short_next", "short_one_col")
        verify(exe, root, split, "short_six", "short_one")
        if pilot:
            return
        rows = (HERE / "selected.hpp").read_text(encoding="utf-8").splitlines()
        for objective in ("next", "six"):
            prefix = f"inline constexpr Rule chosen_{objective} = "
            [rule] = [
                r.removeprefix(prefix).removesuffix(";")
                for r in rows
                if r.startswith(prefix)
            ]
            verify(exe, root, split, "strong_" + objective, rule)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    run(args.split, pilot=args.pilot)
