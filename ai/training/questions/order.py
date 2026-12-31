"""Check whether two different positions preserve the same proposition."""

from __future__ import annotations

import argparse
import csv
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.questions.panel import WORK
from ai.training.questions.run import Observations
from ai.training.questions.score import scores
from ai.training.questions.sense import collect, display, report

if TYPE_CHECKING:
    from ai.training.questions.panel import Words
    from ai.training.questions.sense import Row


def third(left: Words, right: Words, h: str) -> Words:
    """Keep every other word fixed and put H just before End."""
    if left == right or left.count(h) != 1 or right.count(h) != 1:
        return ()
    a = tuple(w for w in left if w != h)
    b = tuple(w for w in right if w != h)
    if a != b or a[-1:] != (".",):
        return ()
    last = (*a[:-1], h, ".")
    return () if last in {left, right} else last


def arrange() -> list[Row]:
    """Use all differences meeting the placement-only criterion without any answers."""
    book = Observations("full")
    moving = book.mobile - book.ends - {book.add}
    result: list[Row] = []
    sizes = Counter[tuple[str, str]]()
    for split in ("separate", "confirm"):
        with (WORK / f"full-{split}.tsv").open(encoding="utf-8", newline="") as file:
            for r in csv.DictReader(file, delimiter="\t"):
                free = r["uid"].isdecimal()
                h = r["source"].casefold().split()[0]
                if (not free and not r["uid"].startswith("b-")) or r["uid"].startswith(
                    "b-author-"
                ):
                    continue
                name = "natural" if free else split
                old, new = (
                    ("previous", "selected")
                    if split == "confirm"
                    else ("realigned", "forced")
                )
                if h not in moving:
                    if third(tuple(r[old].split()), tuple(r[new].split()), h):
                        sizes[(name, "other heads excluded")] += 1
                    continue
                sizes[(name, "pool")] += 1
                if r[old] == r[new]:
                    continue
                sizes[(name, "changed")] += 1
                foil = third(tuple(r[old].split()), tuple(r[new].split()), h)
                if foil:
                    sizes[(name, "presented")] += 1
                    result.append(
                        {
                            "uid": split + "-" + r["uid"],
                            "source": r["source"],
                            "direction": "tell",
                            "role": name,
                            "base": r[old],
                            "swap": r[new],
                            "origin": " ".join(foil),
                        }
                    )
    print(dict(sizes), len(result))
    return result


def agreement(items: list[Row]) -> None:
    """Compare joint acceptability against exact choices by two other writers."""
    lookup = {
        split + "-" + q.row["uid"]: q
        for split in ("confirm", "separate")
        for q in scores(split)
    }
    counts = Counter[tuple[str, bool, bool, bool]]()
    for r in items:
        q = lookup[r["uid"]]
        if not q.accepted:
            continue
        left, right = (
            ("realigned", "forced")
            if r["role"] == "separate"
            else ("previous", "selected")
        )
        counts[
            (
                r["role"],
                q.matches(left),
                q.matches(right),
                r["a"][:2] == r["b"][:2] == "22",
            )
        ] += 1
    print("Role, old exact, new exact, both acceptable", dict(counts))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--collect", action="store_true")
    group.add_argument("--score", action="store_true")
    args = parser.parse_args()
    prompts = arrange()
    if args.collect:
        collect(prompts, "order")
    if args.collect or args.score:
        report(prompts, "order")
        agreement(prompts)
    else:
        display(prompts, "order")
