"""Seal the guesses before loading any title. Audit one entire held-out split."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from hashlib import sha256
from typing import TYPE_CHECKING

from ai.training.boundaries.run import (
    LIMIT,
    OUT,
    SOURCE,
    Positions,
    controls,
    predictions,
    sample,
)
from ai.training.completion.index import Index

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.boundaries.run import Boundary


def write_guesses(split: str, rules: dict[str, Boundary]) -> Path:
    """Persist one verbatim guess per rule per row, leaving abstentions blank."""
    path = OUT / f"{split}.tsv"
    with (
        (SOURCE / f"{split}.txt").open(encoding="utf-8") as leads,
        (SOURCE / f"{split}.ids").open(encoding="utf-8") as ids,
        path.open("w", encoding="utf-8") as output,
    ):
        writer = csv.writer(
            output, delimiter="\t", quoting=csv.QUOTE_NONE, quotechar=None
        )
        for i, (lead, page) in enumerate(zip(leads, ids, strict=True)):
            words = lead.split()
            guesses = predictions(words[: LIMIT + 2], rules)
            if not i:
                writer.writerow(("id", *guesses))
            writer.writerow((page.strip(), *(g.text(words) for g in guesses.values())))
    print(path, sha256(path.read_bytes()).hexdigest())
    return path


def position(words: list[str], title: list[str]) -> int:
    """Find the first exact occurrence, returning zero for absent."""
    for i in range(len(words) - len(title) + 1):
        if words[i] == title[0] and words[i : i + len(title)] == title:
            return i + 1
    return 0


def novelty(index: Index, title: list[str]) -> str:
    """Check for the sequence anywhere in the entire folded training split."""
    codes = index.encode(title)
    if min(codes) < 0:
        return "new Mass"
    return "seen" if index.contains(codes) else "new Collection"


def slices(
    title: list[str], words: list[str], where: int, novel: str, start: int
) -> Iterator[str]:
    """Keep the full denominator. Additional slices can overlap."""
    yield "all"
    yield f"width {min(5, len(title))}"
    yield f"position {min(3, where)}"
    yield novel
    if where:
        yield "present"
        yield "present " + novel
        if len(title) > 1:
            yield "present multi"
            yield "present multi " + novel
        if len(title) <= LIMIT and words[start : start + len(title)] == title:
            yield "reachable"
    if len(title) > 1:
        yield "multi"
    if start:
        yield "opener"
    if "," in title:
        yield "internal comma"
    if "(" in title:
        yield "parenthesis"
    # Descriptive slices only. No word here enters the proposed cuts.
    for marker in ("american", "village", "species", "song"):
        if marker in words:
            yield marker


def evaluate(index: Index, split: str, path: Path, rule: Boundary) -> None:
    """Score exact full titles, then change only the case requirement."""
    methods: dict[str, Counter[str]] = defaultdict(Counter)
    groups: dict[str, Counter[str]] = defaultdict(Counter)
    report = OUT / f"{split}.audit.tsv"
    with (
        (SOURCE / f"{split}.txt").open(encoding="utf-8") as leads,
        (SOURCE / f"{split}.ids").open(encoding="utf-8") as ids,
        path.open(encoding="utf-8") as guesses,
        (SOURCE / f"{split}.titles").open(encoding="utf-8") as titles,
        report.open("w", encoding="utf-8") as output,
    ):
        reader = csv.DictReader(guesses, delimiter="\t", quoting=csv.QUOTE_NONE)
        writer = csv.writer(
            output, delimiter="\t", quoting=csv.QUOTE_NONE, quotechar=None
        )
        writer.writerow(("id", "title", "position", "novelty", "edge", "case", "lead"))
        for row, lead, page, raw in zip(reader, leads, ids, titles, strict=True):
            if row.pop("id") != page.strip():
                raise ValueError("Unaligned rows")
            title = raw.strip()
            folded = title.casefold().split()
            words = lead.casefold().split()
            where = position(words, folded)
            novel = novelty(index, folded)
            exact = bool(position(lead.split(), title.split()))
            correct = {
                key: value.casefold() == title.casefold() for key, value in row.items()
            }
            writer.writerow(
                (
                    page.strip(),
                    title,
                    where,
                    novel,
                    row["edge"],
                    row["case"],
                    " ".join(lead.split()[:18]),
                )
            )
            for key, guess in row.items():
                counts = methods[key]
                counts["answered"] += bool(guess)
                counts["width"] += len(guess.split()) == len(folded)
                counts["exact"] += guess == title
                counts["folded"] += correct[key]
                counts["won"] += correct[key] and not correct["edge"]
                counts["lost"] += not correct[key] and correct["edge"]
            for label in slices(folded, words, where, novel, rule.begin(words)):
                subtotal = groups[label]
                subtotal["n"] += 1
                subtotal["exactly present"] += exact
                subtotal["present"] += bool(where)
                subtotal["answered"] += bool(row["edge"])
                subtotal["exact"] += row["edge"] == title
                for key in ("first", "fixed2", "case", "edge", "eight", "fallback"):
                    subtotal[key] += correct[key]
    print(report)
    for title, table in (("methods", methods), ("groups", groups)):
        keys = list(next(iter(table.values())))
        print(title, *keys, sep="\t")
        for name, counts in table.items():
            print(name, *(counts[key] for key in keys), sep="\t")


def main() -> None:
    """Run the same discovery and controls on either evaluation split."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    split = parser.parse_args().split
    OUT.mkdir(exist_ok=True)
    index = Index(SOURCE / "index")
    table = Positions.observe(sample(index))
    table.show()
    rules = controls(index, table)
    path = write_guesses(split, rules)
    evaluate(index, split, path, rules["edge"])


if __name__ == "__main__":
    main()
