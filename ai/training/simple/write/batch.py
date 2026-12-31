"""Keep paired, differing-title, discovered and permuted trials separate."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.simple.write.free import assess
from ai.training.simple.write.prepare import (
    GROUPS,
    SOURCE,
    SPLITS,
    WORK,
    openings,
    rows,
    training,
)
from ai.training.simple.write.run import DICTIONARY, issue, selection
from ai.training.simple.write.score import grade

if TYPE_CHECKING:
    from pathlib import Path


def rivals(split: str) -> str:
    """Substitute same-title ordinary articles whose item identities disagree."""
    part = f"rival-{split}"
    root = SOURCE / "different"
    sources = rows(root / f"{split}.rival.en.txt")
    targets = rows(root / f"{split}.simple.txt")
    n = 0
    with (WORK / f"{part}.questions").open("w", encoding="utf-8") as out:
        for i, (a, b) in enumerate(zip(sources, targets, strict=True)):
            if a and b:
                print(i, a, sep="\t", file=out)
                for w in b.split():
                    print("+", w, sep="\t", file=out)
                n += 1
    if not n:
        raise ValueError("Missing rivals")
    print(part, n, "ordinary rivals")
    return part


def execute(part: str, group: str, lexicon: Path | None, *, full: bool) -> None:
    """Generate and retain the replies before asking which are correct."""
    p = issue(part, group, selection(), brief=False, lexicon=lexicon, pilot=False)
    train = WORK / f"{group}.pairs"
    prompts = WORK / f"{part}.questions"
    grade(p, train, prompts)
    if full:
        assess(p, train, prompts)


def main() -> None:
    """Use one named partition at a time."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "task", choices=("prepare", "primary", "different", "rival", "controls")
    )
    parser.add_argument("split", nargs="?", choices=SPLITS)
    args = parser.parse_args()
    if args.task == "prepare":
        for group in GROUPS:
            training(group)
        return
    if not args.split:
        parser.error("Name one split")
    if args.task == "rival":
        execute(rivals(args.split), "ordinary", None, full=False)
    elif args.task == "controls":
        for group in GROUPS:
            if group != "ordinary":
                execute(args.split, group, None, full=False)
    else:
        part = ("different-" if args.task == "different" else "") + args.split
        openings(part)
        execute(part, "ordinary", DICTIONARY, full=True)


if __name__ == "__main__":
    main()
