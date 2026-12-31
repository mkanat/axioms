"""Align on a returned phrase and read the next six positions."""

from __future__ import annotations

import argparse
import subprocess

from ai.training.recurrence.after.prepare import OUT, read
from ai.training.recurrence.ledger import DATA, SOURCE
from ai.training.recurrence.suffix.write import generate
from ai.training.recurrence.survey import compile_program

KINDS = ("observed", "generated")


def control(split: str) -> None:
    """Get literal suffix votes at *exactly* the openings used by the return writers."""
    request = OUT / f"{split}.ends"
    with request.open("w", encoding="utf-8") as f:
        for group, kind in enumerate(KINDS):
            for i, r in enumerate(read(split, kind)):
                print(i * 2 + group, len(r.visible), *r.visible, file=f)
    generate(request, OUT / f"{split}.suffix")


def run(split: str) -> None:
    """Write all predictions, without inspecting any answer."""
    exe = compile_program("after/follow")
    subprocess.run(
        [exe, SOURCE / "index", DATA, *(OUT / f"{split}.{kind}" for kind in KINDS)],
        check=True,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("--control", action="store_true")
    args = parser.parse_args()
    if args.control:
        control(args.split)
    else:
        run(args.split)
