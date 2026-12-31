"""Send only the prepared modified paragraphs to the ordinary description writer."""

from __future__ import annotations

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.descriptions.checks.requests import location, verify
from ai.training.descriptions.write import channel
from ai.training.descriptions.write import run as writer


def run(
    split: str,
    *,
    pilot: bool = False,
    breadth: bool = False,
    competition: bool = False,
    two: bool = False,
) -> None:
    """Use a private binary, borrowing only the already-built training index."""
    base = location(split, pilot=pilot) / "move"
    if competition:
        base /= "competition"
    if two:
        if competition or not breadth:
            raise ValueError("Use the supplementary batch for the two-word study")
        base /= "two"
    data = writer.root(pilot=pilot)
    source = data / "breadth" if breadth else data
    verify(source / f"{split}.blank.sha256")
    prompt = base / f"{split}.inputs.tsv"
    verify(base / f"{split}.inputs.sha256", prompt, base / f"{split}.questions.tsv")
    with TemporaryDirectory(dir=base) as temp:
        work = Path(temp)
        (work / "index").symlink_to(
            (data / "index").resolve(), target_is_directory=True
        )
        if breadth:
            channel.issue(
                work, prompt, base / "breadth", channel.Trial(split), area="breadth"
            )
        else:
            writer.issue(work, prompt, base / "answers", split, "blank")


if __name__ == "__main__":
    cmd = argparse.ArgumentParser(description=__doc__)
    cmd.add_argument("split", choices=("dev", "test"))
    cmd.add_argument("--pilot", action="store_true")
    cmd.add_argument("--breadth", action="store_true")
    cmd.add_argument("--competition", action="store_true")
    cmd.add_argument("--two", action="store_true")
    args = cmd.parse_args()
    run(
        args.split,
        pilot=args.pilot,
        breadth=args.breadth,
        competition=args.competition,
        two=args.two,
    )
