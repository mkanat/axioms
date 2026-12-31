"""Count correct and reversed preferences, including failure to distinguish names."""

from __future__ import annotations

import argparse
import csv
from collections import Counter
from itertools import batched
from typing import TYPE_CHECKING, NamedTuple

from ai.training.names.run import SOURCES
from ai.training.phrasing.contrasts.run import OUT

if TYPE_CHECKING:
    from collections.abc import Callable, Sequence
    from pathlib import Path

type Row = dict[str, str]


class Choice(NamedTuple):
    """Retain a prediction and the independently stored placement."""

    row: Row
    key: Row

    def sign(self, method: str) -> int:
        """Positive favors the actual continuation, negative the competing one."""
        score = int(self.row[method])
        return score if self.key["heading"] == self.row["a"] else -score


def read(path: Path) -> list[Row]:
    """Read complete rows, preserving empty descriptor lists."""
    with path.open(encoding="utf-8") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def sample(folder: Path) -> list[Choice]:
    """Verify the order and unique use of all phrases, titles and source rows."""
    keys = read(folder / "keys.tsv")
    items = read(folder / "comparison.tsv")
    if any(
        len({k[field] for k in keys}) != len(keys)
        for field in ("row", "phrase", "heading")
    ):
        raise ValueError("Reused phrase, article or heading")
    cases = []
    for i, (row, key) in enumerate(zip(items, keys, strict=True)):
        if key["phrase"] != row["phrase"] or i != int(row["i"]):
            raise ValueError("Different phrase or position")
        if key["heading"] not in {row["a"], row["b"]}:
            raise ValueError("Missing name")
        if i % 2:
            prev = items[i - 1]
            if any(prev[k] != row[k] for k in ("a", "b")):
                raise ValueError("Different alternatives")
            if prev["phrase"].split()[::2] != row["phrase"].split()[::2]:
                raise ValueError("Changed outer Mass")
        cases.append(Choice(row, key))
    return cases


def tally(choices: Sequence[Choice], method: str) -> Counter[str]:
    """Separate complete discrimination from easy agreement with one prompt."""
    out: Counter[str] = Counter()
    for a, b in batched(choices, 2):
        x, y = a.sign(method), b.sign(method)
        out["right"] += (x > 0) + (y > 0)
        out["wrong"] += (x < 0) + (y < 0)
        out["tied"] += (x == 0) + (y == 0)
        out["both"] += x > 0 and y > 0
        out["reversed"] += x < 0 and y < 0
        out["repeat"] += (x > 0 and y < 0) or (y > 0 and x < 0)
    return out


def subset(
    label: str,
    cases: list[Choice],
    predicate: Callable[[Row], bool],
    methods: list[str],
) -> None:
    """Condition on both prompts together, keeping the same candidate pool."""
    selected = [
        p
        for block in batched(cases, 2)
        if all(predicate(t.row) for t in block)
        for p in block
    ]
    print(label, len(selected) // 2, "pairs")
    for mode in methods:
        print(mode, *tally(selected, mode).values())


def report(source: str, split: str) -> None:
    """Compare rules on all eligible positions plus coverage and novelty checks."""
    folder = OUT / f"{source}-{split}"
    choices = sample(folder)
    all_words = Counter(w for t in choices for w in t.row["words"].split())
    print("terms", len(all_words), "top five", all_words.most_common(5))
    print("nonempty", sum(bool(t.row["words"]) for t in choices))
    print(
        "coverage both",
        sum(
            bool(a.row["words"]) and bool(b.row["words"])
            for a, b in batched(choices, 2)
        ),
    )
    print("method", *tally(choices, "inferred"))
    subset("all", choices, lambda _: True, list(choices[0].row)[11:])
    subset(
        "both openings long", choices, lambda r: r["full"] == "1", ["inferred", "later"]
    )
    subset(
        "both signs available",
        choices,
        lambda r: int(r["matched"]) > 0,
        ["matched_after", "matched_before"],
    )
    if split == "test":
        previous = read(OUT / f"{source}-dev" / "available.tsv")
        names = {x["heading"] for x in previous}
        phrases = {x["phrase"] for x in previous}
        subset(
            "unseen names and phrases",
            choices,
            lambda r: (
                r["a"] not in names
                and r["b"] not in names
                and r["phrase"] not in phrases
            ),
            ["inferred", "visible", "add", "rotated"],
        )
    for direction in (1, -1):
        examples = [
            (a.key, a.row["words"], b.key, b.row["words"])
            for a, b in batched(choices, 2)
            if direction * a.sign("inferred") > 0 and direction * b.sign("inferred") > 0
        ]
        for e in examples[:2]:
            print(direction, *e)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", choices=SOURCES, default="structured")
    parser.add_argument("--split", choices=["dev", "test"], default="dev")
    args = parser.parse_args()
    report(args.source, args.split)
