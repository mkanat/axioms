"""Write from a new source and optional opening, using discovered pairs alone."""

from __future__ import annotations

import argparse
import subprocess
from itertools import starmap
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.corpus.encyclopedia import tokenize
from ai.training.editions.unpaired.align.run import CORE, discover
from ai.training.editions.unpaired.cohort import OUT, PILOT, TEST, directions
from ai.training.editions.unpaired.probe import compile_votes, recount
from ai.training.editions.unpaired.write.run import HEADER, compile_program
from ai.training.editions.write.run import WIDE

if TYPE_CHECKING:
    from collections.abc import Sequence


def inventory(source: Path, dest: Path) -> int:
    """Tokenize whole passages, one per input line, discarding empty lines."""
    count = 0
    with source.open(encoding="utf-8") as f, dest.open("w", encoding="utf-8") as out:
        for line in f:
            x = tokenize(line).casefold()
            if x:
                print(x, file=out)
                count += 1
    if not count:
        raise ValueError(f"No passages in {source}")
    return count


def training(files: Sequence[Path], stage: str, root: Path) -> Path:
    """Read two unordered collections with no editorial information or answers."""
    paths = [root / name for name in ("left", "right")]
    counts = list(starmap(inventory, zip(files, paths, strict=True)))
    work = root / "align"
    pairs = discover(paths[0], paths[1], work, core=True)
    print("Passages in each collection", *counts)
    print("Pairs recovered", *(f"{name}={len(pairs[name])}" for name in CORE))
    if not pairs[stage]:
        raise ValueError(
            "No pairs recovered. The search needs shared uncommon words in "
            "several passages and is unsuitable for very small collections."
        )
    return work / f"{stage}.tsv"


def predict(program: Path, train: Path, prompt: str) -> dict[str, str]:
    """Use the actual study writer on a single visible prompt."""
    result = subprocess.run(
        [program, train],
        input=prompt + "\n",
        encoding="utf-8",
        capture_output=True,
        check=True,
    )
    header, line = result.stdout.splitlines()
    if header + "\n" != HEADER:
        raise ValueError("Changed forecast schema")
    return dict(zip(header.split("\t"), line.split("\t"), strict=True))


def demonstrate(
    train: Path, root: Path, source: str, opening: str, *, trace: bool
) -> None:
    """Offer only the source and visible target to an independent writer."""
    x, y = tokenize(source).casefold(), tokenize(opening).casefold()
    if not x:
        raise ValueError("Supply at least one source token")
    prompt = x + "\t" + y
    response = predict(compile_program(root), train, prompt)
    label = (
        "Complete ending" if len(y.split()) in {0, WIDE} else "Next six or earlier End"
    )
    print("Source", x)
    print("Opening", y or "[Start]")
    print(label, response["strong"])
    if not trace:
        return
    print("Copy after literal placement", response["align"])
    print("Stop after changing once", response["limited"])
    observed = recount(compile_votes(root), train, [prompt])[0]
    if " ".join(observed.words) != response["strong"]:
        raise ValueError("Independent vote replay differs from the writer")
    print("Changes with at most six supporting positions")
    for vote in observed.votes:
        print(
            "At",
            vote.x,
            vote.y,
            "exchange",
            *vote.consumed,
            "for",
            *vote.offered,
            "with",
            len(vote.sites),
            "of",
            vote.total,
            "votes",
        )
        print("Training row, source and target offsets", *vote.sites)


def main() -> None:
    """Read a prepared selection or discover pairs from two user text files."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source")
    parser.add_argument("opening", nargs="?", default="")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--direction", choices=tuple(directions((*PILOT, *TEST))))
    group.add_argument(
        "--collections", nargs=2, type=Path, metavar=("SOURCE", "TARGET")
    )
    parser.add_argument("--stage", choices=CORE, default="second")
    parser.add_argument("--trace", action="store_true")
    args = parser.parse_args()
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        if args.collections:
            train = training(args.collections, args.stage, root)
        else:
            train = OUT / args.direction / "pairs" / f"{args.stage}.tsv"
            if not train.is_file():
                split = "pilot" if args.direction in directions(PILOT) else "test"
                parser.error(
                    f"First run python3 -m ai.training.editions.unpaired.prepare {split}"
                )
        demonstrate(train, root, args.source, args.opening, trace=args.trace)


if __name__ == "__main__":
    main()
