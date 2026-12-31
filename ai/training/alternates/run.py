"""Rebuild the text-only tables or score a held-out split in bounded memory."""

from __future__ import annotations

import argparse
import subprocess
import sys

TRAIN = (
    "prepare encode",
    "prepare inventory",
    "prepare sample",
    "check",
    "nominate",
    "placement.offers",
    "shared open",
    "support",
    "placement.novel",
    "construction.evaluate train",
    "layout.observe",
    "layout.transfer",
    "layout.replay",
    "layout.partners",
)

SCORE = (
    "references",
    "discovery",
    "review",
    "contrast",
    "shared",
    "judge",
    "isolation.evaluate",
    "placement.outcomes",
    "placement.tally",
    "construction.evaluate",
    "layout.score",
    "layout.orders",
    "layout.move",
)


def run(stage: str) -> None:
    """Keep training and editorial evidence in separate commands."""
    steps = TRAIN if stage == "train" else SCORE
    if stage == "test":
        steps = (*steps, "fresh")
    for command in steps:
        parts: list[str] = list(command.split())
        step, *args = parts
        if stage != "train":
            args.append(stage)
        print(f"[{step}]", flush=True)
        subprocess.run(
            [sys.executable, "-m", f"ai.training.alternates.{step}", *args], check=True
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=["train", "dev", "test"])
    run(parser.parse_args().stage)
