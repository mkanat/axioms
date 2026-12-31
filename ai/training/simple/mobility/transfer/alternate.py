"""Replay supplementary checks with the same openings and concealed assignments as before."""

from __future__ import annotations

import argparse
import subprocess
from typing import TYPE_CHECKING

from ai.training.simple.mobility.transfer.run import (
    EDITIONS,
    OUT,
    PARTS,
    compile_tool,
    digest,
)
from ai.training.simple.mobility.transfer.score import verified

if TYPE_CHECKING:
    from pathlib import Path


def joint(program: Path, folder: Path) -> None:
    """Combine already saved decisions in the two priority orders."""
    for name in ("sampled", "chosen", "scored"):
        verified(folder / f"{name}.sha256")
    subprocess.run([program, folder], check=True)
    digest(
        [folder / name for name in ("joint.tsv", "concentration.tsv")],
        folder / "both.sha256",
    )


def refine(choose: Path, compare: Path, dest: Path, folder: Path, side: str) -> None:
    """Obtain additional decisions and then compare them on the common questions."""
    verified(folder / "issued.sha256")
    verified(folder / "scored.sha256")
    subprocess.run([choose, dest, folder, side], check=True)
    digest([folder / name for name in ("tied", "narrow")], folder / "refined.sha256")
    subprocess.run([compare, dest, folder, side], check=True)
    digest([folder / "refine.tsv"], folder / "compared.sha256")


def main() -> None:
    """Run only on previous partitions selected explicitly."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parts", nargs="+", choices=PARTS)
    parser.add_argument("--side", choices=EDITIONS)
    parser.add_argument("--different", action="store_true")
    parser.add_argument("--phase", choices=("joint", "refine", "both"), default="both")
    args = parser.parse_args()
    root = OUT / "different" if args.different else OUT
    if args.phase != "joint":
        verified(OUT / "train.sha256")
        verified(OUT / "strong.sha256")
        refine_programs = (compile_tool(OUT, "refine"), compile_tool(OUT, "compare"))
    else:
        refine_programs = None
    joint_program = compile_tool(OUT, "joint") if args.phase != "refine" else None
    for part in args.parts:
        for side in (args.side,) if args.side else EDITIONS:
            folder = root / f"{part}.{side}"
            print(folder, flush=True)
            if joint_program:
                joint(joint_program, folder)
            if refine_programs:
                refine(*refine_programs, OUT, folder, side)


if __name__ == "__main__":
    main()
