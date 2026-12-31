"""Run the first two predeclared development decisions."""

from __future__ import annotations

import argparse
import csv
from typing import TYPE_CHECKING

from ai.training.simple.write.prepare import WORK
from ai.training.simple.write.run import DICTIONARY, Choice, issue, path
from ai.training.simple.write.score import grade, validate

if TYPE_CHECKING:
    from pathlib import Path

PREVIOUS = (
    "near",
    "longer",
    "equal",
    "active",
    "stable",
    "license",
    "licensed",
    "license_near",
    "license_long",
    "license_stable",
)
JOINT = (
    "first",
    "three",
    "vote",
    "unanimous",
    "once",
    "merge",
    "hybrid",
    "hybrid_merge",
    "retreat",
    "reverse",
    "widest",
    "concur",
    "either",
    "direct",
    "marked",
    "strict",
)
ORDER = ("six", "through", "next")


def select(file: Path, names: tuple[str, ...]) -> str:
    """Use article openings with a nonempty prefix and six more positions first."""
    scores: dict[str, dict[str, int]] = {n: {} for n in names}
    with file.open(encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            if (
                row["group"] == "all"
                and row["comparison"] == "base"
                and row["method"] in scores
            ):
                scores[row["method"]][row["question"]] = int(row["hits"])
    return max(names, key=lambda n: tuple(scores[n][k] for k in ORDER))


def main() -> None:
    """Print the decision without changing the commands used in later runs."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--read-only", action="store_true", help="use both sets of existing results"
    )
    args = parser.parse_args()
    old = WORK / "pilot" / "calibrate"
    validate(old)
    base = select(path(old, "effects.tsv"), PREVIOUS)
    print("Selected independent rule", base, flush=True)
    trial = WORK / "trial"
    if not args.read_only:
        p = issue(
            "calibrate",
            "ordinary",
            Choice(base, "vote"),
            brief=False,
            lexicon=DICTIONARY,
            pilot=False,
            destination=trial,
        )
        grade(p, WORK / "ordinary.pairs", WORK / "calibrate.questions")
    validate(trial / "calibrate")
    joint = select(path(trial / "calibrate", "effects.tsv"), JOINT)
    print(base, joint)


if __name__ == "__main__":
    main()
