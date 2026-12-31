"""Run the two anonymous follow-ups on book observations and visible words."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path

from ai.training.lexicon.observations.senses.fresh import AUGMENT, ORDER
from ai.training.lexicon.observations.senses.training import TRAIN


def compile_program(name: str, destination: Path) -> Path:
    """Build one of the two counters or the book partitioner."""
    folder = "order" if name == "arrange" else "augment"
    source = Path(__file__).with_name(folder) / f"{name}.cpp"
    command = (destination / name).absolute()
    subprocess.run(
        [
            "g++",
            "-std=c++20",
            "-Wall",
            "-Wextra",
            "-Werror",
            "-O3",
            source,
            "-o",
            command,
        ],
        check=True,
    )
    return command


def run(task: str) -> None:
    """Produce all anonymous predictions without opening a hidden answer."""
    if task == "order":
        subprocess.run([compile_program("arrange", ORDER), TRAIN, ORDER], check=True)
    else:
        program = compile_program("offer", AUGMENT)
        for phase in ("0", "1", "2"):
            subprocess.run([program, TRAIN, AUGMENT, phase], check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=("order", "augment"))
    run(parser.parse_args().task)
