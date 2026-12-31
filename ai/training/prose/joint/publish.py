"""Score alternatives on development, then publish decisions using the frozen header."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.prose.joint.gap.run import directory
from ai.training.prose.joint.review import read
from ai.training.prose.joint.run import HERE, folder, program
from ai.training.prose.run import home

if TYPE_CHECKING:
    from collections.abc import Sequence

    from ai.training.prose.joint.review import Record

LABELS = ("next", "six", "rare_next", "rare_six", "gap_next", "gap_six")


def winner(table: Sequence[Record], group: str, horizon: str) -> str:
    """Keep the first co-winner in the declared order."""
    rows = (r for r in table if r["group"] == group and r["horizon"] == horizon)
    return max(rows, key=lambda r: int(r["all_after"]))["method"]


def selection(first: Sequence[Record]) -> list[str]:
    """Select the two rules separately at each horizon."""
    return [winner(first, g, h) for h in ("1", "6") for g in ("rare", "gap")]


def header(first: Sequence[str], both: Sequence[Record]) -> str:
    """Write the development choices without editing the source tree."""
    x, y, z, w = first
    a, b = (winner(both, "both", h) for h in ("1", "6"))
    return f"""// Selected on development by publish.py. See selection.md.
#pragma once
#include "combine.hpp"

namespace joint_writer {{
inline constexpr Preference selected_next{{{x}, ::gap::{y}, {a}}};
inline constexpr Preference selected_six{{{z}, ::gap::{w}, {b}}};
}} // namespace joint_writer
"""


def arguments(split: str, *, pilot: bool) -> list[Path | str]:
    """Share the two precomputed ballot paths."""
    return [
        home(pilot=pilot),
        split,
        folder(pilot=pilot) / f"{split}.rows",
        directory(split, pilot=pilot) / "forecasts",
    ]


def issue(split: str, *, pilot: bool) -> None:
    """Use only the compiled choices. Read no outcomes in this step."""
    dest = folder(pilot=pilot)
    with TemporaryDirectory(dir=dest) as tmp:
        subprocess.run(
            [program("publish"), *arguments(split, pilot=pilot), tmp], check=True
        )
        for label in LABELS:
            (Path(tmp) / label).replace(dest / f"{split}.{label}")


def judge(split: str, *, pilot: bool) -> None:
    """Report every contrast. Pair only the development choices in test."""
    out = folder(pilot=pilot)
    stem = home(pilot=pilot) / "prose" / "literal"
    with TemporaryDirectory(dir=out) as tmp:
        work = Path(tmp)
        if pilot:
            first = six = work / "empty"
            first.touch()
        else:
            first, six = (stem / f"{split}.strong_{mode}" for mode in LABELS[:2])
        exe = program("judge")
        cmd = [exe, *arguments(split, pilot=pilot), first, six]
        with (work / "rules").open("w", encoding="utf-8") as f:
            subprocess.run(cmd, stdout=f, check=True)
        if split == "dev":
            choices = selection(read(work / "rules"))
        else:
            choices = selection(read(HERE / "results" / "dev.rules.tsv"))
            expected = header(choices, read(HERE / "results" / "dev.both.tsv"))
            if (HERE / "selected.hpp").read_text(encoding="utf-8") != expected:
                raise ValueError("The frozen choices do not match development")
        with (work / "both").open("w", encoding="utf-8") as f:
            subprocess.run([*cmd, *choices], stdout=f, check=True)
        if split == "dev":
            chosen = header(choices, read(work / "both"))
            (out / "selected.hpp").write_text(chosen, encoding="utf-8")
            print(chosen)
        for label in ("rules", "both"):
            (work / label).replace(out / f"{split}.{label}.tsv")


def verify(split: str, spacing: int, *, pilot: bool) -> None:
    """Compare live calls to all materialized vote records at selected cuts."""
    base, label, rows, forecasts = arguments(split, pilot=pilot)
    gap = Path(forecasts).parent
    subprocess.run(
        [program("verify"), base, rows, gap, label, str(spacing)], check=True
    )


def main() -> None:
    """Separate development choice from author-free execution."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("judge", "issue", "verify"))
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--spacing", type=int)
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("Use pilot development only")
    if args.action == "judge":
        judge(args.split, pilot=args.pilot)
    elif args.action == "issue":
        issue(args.split, pilot=args.pilot)
    else:
        spacing = args.spacing or (1 if args.pilot else 4099)
        verify(args.split, spacing, pilot=args.pilot)


if __name__ == "__main__":
    main()
