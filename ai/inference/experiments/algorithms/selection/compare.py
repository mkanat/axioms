"""Validate the selection trials and adjust all CPU comparisons together."""

from __future__ import annotations

import os
from pathlib import Path

from ai.inference.experiments.algorithms.propagation.compare import (
    design,
    read,
    summarize,
)

ROOT = Path(__file__).parent


def main() -> None:
    """Include index setup in every comparison. Only geometry has a deadline."""
    plan = design(ROOT / "design.csv")
    groups = read(
        Path(os.environ.get("INFERENCE_RESULTS", ROOT)),
        plan,
        timed=frozenset({"timed"}),
    )
    summarize(groups, plan)


if __name__ == "__main__":
    main()
