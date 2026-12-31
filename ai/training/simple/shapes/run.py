"""Run the published studies with explicit cohort selections and bounded memory."""

from __future__ import annotations

import argparse
import subprocess
import sys

from ai.training.simple.shapes.rows import ARTICLES


def execute(module: str, *args: str) -> None:
    """Release each worker's tables before loading the next worker."""
    print("running", module, *args, flush=True)
    subprocess.run(
        [sys.executable, "-m", f"ai.training.simple.shapes.{module}", *args], check=True
    )


def train() -> None:
    """Use only the paired introductions assigned to training."""
    for name in ("observe", "extend", "audit", "repetition", "reorder", "origins"):
        execute(name)
    execute("origins", "--additional")


def issue(parts: list[str]) -> None:
    """Generate and seal decisions without running any scoring procedure."""
    for part in parts:
        execute("fast", part)
    for name in ("certain", "family", "echo", "compose"):
        execute(name, *parts)


def score(parts: list[str]) -> None:
    """Run unrestricted comparisons first, then the diagnostics with partial input."""
    execute("score", *parts)
    execute("certain", "--score", *parts)
    for name in ("family_score", "echo_score", "compose_score", "probe"):
        execute(name, *parts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="phase", required=True)
    commands.add_parser("train")
    for phase in ("issue", "score"):
        commands.add_parser(phase).add_argument(
            "part", nargs="+", choices=(*ARTICLES, "prompts")
        )
    args = parser.parse_args()
    if args.phase == "train":
        train()
    elif args.phase == "issue":
        issue(args.part)
    else:
        score(args.part)
