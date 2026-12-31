"""Transfer four markers across segmentations and relax their right boundary."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from contextlib import ExitStack
from typing import TYPE_CHECKING

from ai.training.boundaries.run import LIMIT, STRIDE, Boundary, Positions
from ai.training.unspaced_titles.run import OUT, SOURCE, sample
from ai.training.unspaced_titles.score import letters
from ai.training.unspaced_titles.spread import ALTERNATE

if TYPE_CHECKING:
    from pathlib import Path


def discover() -> dict[str, Boundary]:
    """Keep the training article origins fixed in all three tokenizations."""
    files = {
        "inferred": (SOURCE / "train.txt", STRIDE),
        "spread": (OUT / "sample.txt", 2),
        "given": (SOURCE / "train.orig", STRIDE),
    }
    return {
        key: Boundary.from_table(Positions.observe(sample(path, 0, stride)))
        for key, (path, stride) in files.items()
    }


def left(words: list[str], rule: Boundary) -> str:
    """Test a marker from each eligible opening, regardless of its own ending."""
    start = rule.begin(words)
    text = "".join(words)
    position = sum(len(w) for w in words[:start])
    for i in range(start + 1, min(len(words), start + LIMIT + 1)):
        position += len(words[i - 1])
        if text.startswith(tuple(rule.markers), position):
            return " ".join(words[start:i])
    return ""


def freeze(split: str, rules: dict[str, Boundary]) -> Path:
    """Record every ordered pair of learning and application conditions."""
    files = {
        "inferred": SOURCE / f"{split}.txt",
        "spread": ALTERNATE / f"{split}.txt",
        "given": SOURCE / f"{split}.orig",
    }
    target = OUT / f"{split}.cross.tsv"
    with ExitStack() as stack, target.open("w", encoding="ascii") as out:
        streams = [
            stack.enter_context(path.open(encoding="ascii")) for path in files.values()
        ]
        writer = csv.writer(out, delimiter="\t", lineterminator="\n")
        for i, group in enumerate(zip(*streams, strict=True)):
            if len({letters(line) for line in group}) != 1:
                raise ValueError("Changed test letters")
            guesses: dict[str, str] = {}
            for name, line in zip(files, group, strict=True):
                words = line.lower().split()
                for key, rule in rules.items():
                    guesses[f"{key} to {name}"] = rule.find(words).text(words)
                    guesses[f"{key} to {name} left"] = left(words, rule)
            if not i:
                writer.writerow(guesses)
            writer.writerow(guesses.values())
    return target


def scores(split: str, path: Path) -> None:
    """Count exact decisions and changes versus the original four markers."""
    totals: dict[str, Counter[str]] = defaultdict(Counter)
    with (
        path.open(encoding="ascii") as guesses,
        (OUT / f"{split}.seen.tsv").open(encoding="ascii") as labels,
    ):
        rows = csv.DictReader(guesses, delimiter="\t")
        for row, line in zip(rows, labels, strict=True):
            title, seen, _ = line.split("\t")
            target = letters(title)
            for key, value in row.items():
                source = key.split()[2]
                prior = row[f"{source} to {source}"]
                hit = bool(target) and letters(value) == target
                base = bool(target) and letters(prior) == target
                counts = totals[key]
                counts["rows"] += 1
                counts["letters"] += hit
                counts["spaces"] += hit and value == title
                counts["gain"] += hit and not base
                counts["loss"] += base and not hit
                counts["new letters"] += hit and seen == "0"
                counts["new spaces"] += hit and seen == "0" and value == title
    for key, counts in totals.items():
        print(split, key, dict(counts))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("splits", nargs="+", choices=("dev", "test"))
    parser.add_argument("--score", action="store_true")
    args = parser.parse_args()
    if args.score:
        for partition in args.splits:
            scores(partition, OUT / f"{partition}.cross.tsv")
    else:
        methods = discover()
        for partition in args.splits:
            print(freeze(partition, methods))
