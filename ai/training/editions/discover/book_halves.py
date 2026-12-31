"""Remove whole groups of books from the two independently sorted training texts."""

from __future__ import annotations

import argparse
import subprocess
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.corpus.editions.lookup import DEST
from ai.training.editions.discover.common import (
    OUT,
    PRIMARY,
    compile_study,
    lines,
    pair,
)
from ai.training.editions.discover.measure import (
    cards,
    groups,
    read,
    references,
    summary,
)
from ai.training.editions.discover.multiple import write
from ai.training.editions.discover.quotas import assign

if TYPE_CHECKING:
    from pathlib import Path

HERE = OUT / PRIMARY
PARTS = ("aa", "ab", "ba", "bb")
RULES = (
    "literal",
    "flank",
    "topic_either",
    "gap_either",
    "edge_either",
    "quota",
    "thin0",
    "thin1",
    "thin2",
)
FAMILIES = (
    ("1SA", "2SA", "1KI", "2KI", "1CH", "2CH"),
    ("MAT", "MRK", "LUK"),
    ("1CO", "2CO"),
    ("1TI", "2TI"),
    ("1TH", "2TH"),
)


def halves(counts: Counter[str]) -> dict[str, str]:
    """Keep related works together and balance by number of retained passages."""
    families: list[tuple[str, ...]] = list(FAMILIES)
    keep = {w for group in families for w in group}
    families.extend((book,) for book in counts if book not in keep)

    def size(group: tuple[str, ...]) -> int:
        return sum(counts[w] for w in group)

    current: Counter[str] = Counter()
    result: dict[str, str] = {}
    for group in sorted(families, key=lambda g: (-size(g), g)):
        which = min("ab", key=current.__getitem__)
        current[which] += size(group)
        result.update(dict.fromkeys(group, which))
    return result


def prepare(folder: Path = HERE) -> None:
    """Consult only the book field when deciding which texts to retain."""
    books = [
        r.split()[0]
        for r in (DEST / "train.ids").read_text(encoding="utf-8").splitlines()
    ]
    side = halves(Counter(books))
    for g in "ab":
        print(g, *sorted(w for w in set(books) if side[w] == g), flush=True)
    for i, name in enumerate(pair(PRIMARY)):
        texts = lines(DEST / f"train.{name}.txt", "full", 0)
        for k in PARTS:
            out = folder / k / "train"
            out.mkdir(exist_ok=True, parents=True)
            chosen = sorted(
                t for b, t in zip(books, texts, strict=True) if side[b] == k[i]
            )
            with (out / f"{name}.txt").open("w", encoding="utf-8") as f:
                for row in chosen:
                    print(*row, file=f)


def discover() -> None:
    """Apply exactly the same position analysis in the four training conditions."""
    command = compile_study("discover")
    for k in PARTS:
        src = HERE / k / "train"
        with (src / "counts.txt").open("w", encoding="ascii") as f:
            subprocess.run(
                [command, src / "bbe.txt", src / "ylt.txt", src], stdout=f, check=True
            )
        write(src)
        print(
            k,
            len((src / "gap_either.words").read_text(encoding="utf-8").splitlines()),
            flush=True,
        )


def compare(split: str) -> None:
    """Use the full unlabelled spelling counts as fixed weights in every cell."""
    command = compile_study("write")
    full = HERE / "train"
    for panel in ("full", "even"):
        prompts = HERE / split / panel
        for k in PARTS:
            dest = HERE / k / split / panel
            dest.mkdir(exist_ok=True, parents=True)
            subprocess.run(
                [
                    command,
                    full / "bbe.txt",
                    full / "ylt.txt",
                    prompts / "bbe.txt",
                    prompts / "ylt.txt",
                    HERE / k / "train",
                    dest,
                    *RULES,
                ],
                check=True,
            )


def evaluate(split: str) -> None:
    """Evaluate four separate matrices on the same book and chapter assignments."""
    command = compile_study("evaluate")
    for panel in ("full", "even"):
        questions = cards(PRIMARY, split, panel)
        for k in PARTS:
            root = HERE / k / split / panel
            target = root / "references"
            rivals = references(questions, target)
            subprocess.run([command, target, *(root / m for m in RULES)], check=True)
            ledger = {m: read(root / (m + ".ranks"), questions) for m in RULES}
            with (root / "results.tsv").open("w", encoding="ascii") as f:
                print(
                    "group rule n supported alone first ten chapter wins losses ties".replace(
                        " ", "\t"
                    ),
                    file=f,
                )
                for group, sample in groups(questions):
                    for m, r in ledger.items():
                        print(group, m, *summary(r, rivals, sample), sep="\t", file=f)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("train", "write", "measure"))
    parser.add_argument("split", choices=("dev", "test"), nargs="?")
    args = parser.parse_args()
    if args.command == "train" and not args.split:
        prepare()
        discover()
        assign(HERE, PARTS)
    elif args.command == "write" and args.split:
        compare(args.split)
    elif args.command == "measure" and args.split:
        evaluate(args.split)
    else:
        parser.error("Use train alone or specify write or measure with a partition")
