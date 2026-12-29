"""Independent confirmation of the five-Entity restart completion comparison.

The only primary outcome is whether each solver finishes within 250 ms.
Use four new 48-case blocks in a fixed order, with no optional stopping.
"""

from __future__ import annotations

import csv
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.inference.experiments.algorithms.combinations.runner import BLOCKS, run
from ai.inference.experiments.algorithms.propagation.reroute import suites as original

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.combinations.runner import Suite

SEEDS = (31207, 31307, 31407, 31507)


def suites() -> dict[str, Suite]:
    """Retain just the two prespecified methods and the five-Entity generator."""
    generate, methods = original()["five"]
    return {"five": (generate, {m: methods[m] for m in ("Elimination", "Restart")})}


def main() -> None:
    """Keep every trial and renumber consecutive sets of blocks."""
    folder = Path(os.environ.get("INFERENCE_RESULTS", Path(__file__).parent))
    design = suites()
    with (
        TemporaryDirectory() as tmp,
        (folder / "confirm.csv").open("x", encoding="utf-8", newline="") as out,
    ):
        writer = csv.writer(out, lineterminator="\n")
        previous = os.environ.get("INFERENCE_RESULTS")
        os.environ["INFERENCE_RESULTS"] = tmp
        try:
            for batch, seed in enumerate(SEEDS):
                raw = Path(tmp) / f"{seed}.csv"
                run(design, raw, seed)
                with raw.open(encoding="utf-8", newline="") as source:
                    reader = csv.reader(source)
                    header = next(reader)
                    if not batch:
                        writer.writerow(header)
                    for row in reader:
                        row[1] = str(int(row[1]) + batch * BLOCKS)
                        writer.writerow(row)
                out.flush()
        finally:
            if previous is None:
                del os.environ["INFERENCE_RESULTS"]
            else:
                os.environ["INFERENCE_RESULTS"] = previous


if __name__ == "__main__":
    main()
