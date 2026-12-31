"""Try the same cut proposals in longer rows from a separate English corpus."""

from __future__ import annotations

import argparse
from collections import Counter
from itertools import pairwise
from typing import TYPE_CHECKING

from ai.training.unspaced_rewrite.cuts import (
    choices,
    derive,
    edges,
    load,
    positions,
    revised,
)
from ai.training.unspaced_rewrite.learn import BASE, Source, read, save
from ai.training.wordspaces.run import Counts

if TYPE_CHECKING:
    from ai.training.unspaced_rewrite.cuts import Divisions

LIMIT = 52_047_800
LONG = "structured"
LOCAL = ("again", "raw", "mass", "adjacent")


def train() -> None:
    """Take complete inferred rows up to the entire Tatoeba training letter count."""
    folder = BASE.parent / LONG
    where = Source("inferred", LONG)
    path = where.path("train")
    path.parent.mkdir(parents=True, exist_ok=True)
    n = total = 0
    with (folder / "train.txt").open("rb") as original, path.open("wb") as target:
        for row in original:
            width = sum(map(len, row.split()))
            if total + width > LIMIT:
                break
            target.write(row)
            n += 1
            total += width
    print(n, total, flush=True)
    save(where)


def prepare() -> None:
    """Save the same decisions as on the first corpus, including the controls."""
    folder = Source("again", LONG).folder()
    folder.mkdir(parents=True, exist_ok=True)
    rules = derive(LONG)
    for name in LOCAL:
        with (folder / f"{name}.cuts").open("w", encoding="ascii") as out:
            for word, cut in sorted(rules[name].items()):
                print(word, cut, file=out)
        print(name, len(rules[name]))


def adapt(origin: str, recipient: str) -> Divisions:
    """Transfer only positions and require independent fragments locally."""
    votes = positions(p for p, _ in read(Source("inferred", origin)))
    frequency: Counter[str] = Counter()
    alone: set[str] = set()
    for row in Source("inferred", recipient).rows("train"):
        frequency.update(row)
        if len(row) == 1:
            alone.add(row[0])
    # Only an existing vote can make a proposal under the exchange rule.
    active = {k: frequency[k] for k in votes if frequency[k]}
    reduced = Counter(active)
    for word in active:
        for i in votes[word]:
            for fragment in (word[:i], word[i:]):
                reduced[fragment] = frequency[fragment]
    return choices(votes, +reduced, alone, Counter())["again"]


def score(origin: str, recipient: str, panel: str) -> None:
    """Count exact word intervals in both directions of transfer."""
    directory = BASE if recipient == "full" else BASE.parent / LONG
    rules: dict[str, Divisions] = {"unchanged": {}}
    for version in (recipient, origin):
        rules.update({f"{version}.{name}": load(version, name) for name in LOCAL})
    rules["transferred_positions"] = adapt(origin, recipient)
    words = {name: Counts() for name in rules}
    exact: Counter[str] = Counter()
    with (
        (directory / f"{panel}.orig").open(encoding="ascii") as reference,
        (directory / f"{panel}.txt").open(encoding="ascii") as divided,
    ):
        for text, prompt in zip(reference, divided, strict=True):
            target = tuple(text.lower().split())
            source = tuple(prompt.lower().split())
            if "".join(source) != "".join(target):
                raise ValueError("Different letter streams")
            spans = set(pairwise(edges(target)))
            for name, mapping in rules.items():
                result = tuple(revised(source, mapping))
                matched = len(spans.intersection(pairwise(edges(result))))
                words[name].add(matched, len(result), len(target))
                exact[name] += result == target
    for name, mapping in rules.items():
        print(
            recipient,
            name,
            len(mapping),
            words[name].show(),
            f"{words[name].f1():.5f}",
            exact[name],
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=["train", "prepare", "dev", "test"])
    args = parser.parse_args()
    if args.step == "train":
        train()
    elif args.step == "prepare":
        prepare()
    else:
        score("full", LONG, args.step)
        score(LONG, "full", args.step)
