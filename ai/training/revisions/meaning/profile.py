"""Describe the unlabelled inventory and the availability of each form of support."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.revisions.meaning.evidence import SIZES, Arc, matrix
from ai.training.revisions.meaning.positions import (
    DATA,
    DISTINCT,
    MANY,
    UNEQUAL,
    spelling,
)

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.revisions.meaning.evidence import Links, Usage

BASE = (
    "pairs",
    "words",
    "repeated",
    "reciprocal",
    "exposed",
    "signed",
    "neighbors",
    "removed",
)
DIRECT = ("both_disjoint", "stable", "shifted", "sole", "lower", "caps")
INDIRECT = ("chain", "merge", "split", "strict_arms")


def reason(x: str, y: str) -> str:
    """Identify one reason for exclusion before considering repeated exchanges."""
    if any(c.isdigit() for c in x + y):
        if x.isdigit() and y.isdigit():
            return "two_numerals"
        return "other_digit"
    a, b = x.casefold(), y.casefold()
    if a == b:
        return "same_after_folding"
    if min(len(a), len(b)) < 2:
        return "short"
    if set(a.split()).intersection(b.split()):
        return "shared_word"
    return "nonalphabetic"


def screen(folder: Path) -> str:
    """Account for the whole unfiltered inventory, including changes of numbers."""
    totals: Counter[str] = Counter()
    with (folder / "windows").open(encoding="utf-8") as f:
        for line in f:
            x, y = line.split("\t")[8:10]
            totals["kept" if spelling(x, y) else reason(x, y)] += 1
    table = dict(
        line.split()
        for line in (folder / "observed").read_text(encoding="ascii").splitlines()
    )
    if totals["kept"] != int(table["kept"]) or totals.total() != int(
        table["kept"]
    ) + int(table["excluded"]):
        raise ValueError("Unexpected spelling inventory")
    return "".join(f"{k} {v}\n" for k, v in sorted(totals.items()))


def slices(row: Links) -> Iterator[str]:
    """Describe opportunities by spelling, width and replication separately."""
    yield "all"
    if row.flags & DISTINCT:
        yield "strict"
        if row.flags & MANY:
            yield "strict_collection"
    if row.flags & MANY:
        yield "collection"
    else:
        yield "words"
    if row.flags & UNEQUAL:
        yield "unequal"
    support = row.pages if isinstance(row, Arc) else row.count
    if support >= 2:
        yield "repeated"
        if row.flags & DISTINCT:
            yield "strict_repeated"
    if support >= 4:
        yield "four"
    if support >= 8:
        yield "eight"


def flags(row: Links, ordinary: Usage) -> list[str]:
    """Identify what is actually available before any external judgement."""
    result = ["pairs"]
    if ordinary.left and ordinary.right:
        result.append("exposed")
    if ordinary.signed:
        result.append("signed")
    if ordinary.both:
        result.append("neighbors")
    if ordinary.common:
        result.append("removed")
    if isinstance(row, Arc):
        if row.pages >= 2:
            result.append("repeated")
            if row.forward and row.backward:
                result.append("reciprocal")
        values = (
            row.separated,
            row.stable,
            row.shifted,
            row.single,
            row.lower,
            row.caps,
        )
        labels = DIRECT
    else:
        if row.count >= 2:
            result.append("repeated")
        if row.mutual:
            result.append("reciprocal")
        values = (row.chain or row.reverse, row.before, row.after, row.strict_arms)
        labels = INDIRECT
    result.extend(k for k, n in zip(labels, values, strict=True) if n)
    return result


def describe(folder: Path, role: str) -> str:
    """Count spelling pairs, coverage and distinct participating terms."""
    rows: dict[str, Counter[str]] = defaultdict(Counter)
    words: dict[str, set[int]] = defaultdict(set)
    for row, ordinary in matrix(folder, role):
        counts = flags(row, ordinary)
        for group in slices(row):
            rows[group].update(counts)
            words[group].update((row.x, row.y))
    labels = (*BASE, *(DIRECT if role == "arcs" else INDIRECT))
    result: list[str] = [" ".join(("role", "group", *labels))]
    for group, c in rows.items():
        c["words"] = len(words[group])
        result.append(" ".join((role, group, *(str(c[k]) for k in labels))))
    return "\n".join(result) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "train"))
    folder = DATA / parser.parse_args().split
    (folder / "screen").write_text(screen(folder), encoding="ascii")
    for role in SIZES:
        text = describe(folder, role)
        (folder / (role + ".coverage")).write_text(text, encoding="ascii")
        print(text, end="")
