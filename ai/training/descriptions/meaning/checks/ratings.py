"""Check blinded responses and calculate paired judgments on every assigned expression."""

from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.meaning.checks.comparisons import ROOT
from ai.training.descriptions.meaning.checks.sample import (
    ROLES,
    items,
    packets,
    table,
    verify,
)

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator, Sequence

    from ai.training.descriptions.meaning.checks.comparisons import Pair
    from ai.training.descriptions.meaning.checks.sample import Item, Match

CODES = "SNLOCDU"
CLOSE = "SNL"
ALPHABET = frozenset(CODES)
type Ratings = dict[tuple[str, str], str]


class Judgment(NamedTuple):
    """Record consensus and disagreements for a pair of independent readings."""

    close: int
    same: int
    direct: int
    opposition: int
    alternate: int
    loose: int
    unsure: int
    agree: int
    a_close: int
    b_close: int


def both(a: str, b: str) -> Judgment:
    """Keep all items, including uncertainties and disagreements, in the denominator."""
    if len(a) != 1 or len(b) != 1 or a not in CODES or b not in CODES:
        raise ValueError(f"Unknown response {a}, {b}")
    return Judgment(
        int(a in CLOSE and b in CLOSE),
        int(a == b == "S"),
        int(a in "SN" and b in "SN"),
        int(a == b == "O"),
        int(a == b == "C"),
        int(a == b == "D"),
        int("U" in {a, b}),
        int(a == b),
        int(a in CLOSE),
        int(b in CLOSE),
    )


def parse(
    lines: Iterable[str], expected: Sequence[str], allowed: frozenset[str] = ALPHABET
) -> Iterator[tuple[str, str]]:
    """Require all the assigned opaque IDs in order."""
    for line, tag in zip(lines, expected, strict=True):
        tokens = line.split()
        if len(tokens) != 2 or tokens[0] != tag:
            raise ValueError((tag, tokens))
        mark = tokens[1]
        if mark not in allowed:
            raise ValueError(f"Unexpected judgment {mark}")
        yield tag, mark


def displays(root: Path) -> dict[str, list[str]]:
    """Read the original sealed postings without collecting extra files."""
    assigned = {}
    manifest = (root / "sample.sha256").read_text(encoding="utf-8").splitlines()
    for row in manifest:
        path = Path(row.split("  ", 1)[1])
        if path.parent.name == "packets":
            if path.stem in assigned:
                raise ValueError("Duplicate packet name")
            assigned[path.stem] = [
                line.partition("\t")[0]
                for line in path.read_text(encoding="utf-8").splitlines()
            ]
    return assigned


def merge(root: Path, dest: Path, allowed: frozenset[str] = ALPHABET) -> None:
    """Preserve the packet code and each rating in the manually gathered replies."""
    verify(root)
    rows = []
    for name, tags in sorted(displays(root).items()):
        source = root / "answers" / (name + ".txt")
        with source.open(encoding="utf-8") as f:
            rows.extend((name, tag, letter) for tag, letter in parse(f, tags, allowed))
    table(dest, "packet tag letter", rows)


def read(
    questions: Sequence[Item], path: Path, allowed: frozenset[str] = ALPHABET
) -> Ratings:
    """Verify exact item assignment, coverage, order and alphabet."""
    orders = {name: [q.tag for q in batch] for name, batch in packets(questions)}
    values = by_packet(orders, path, allowed)
    if len(values) != len(ROLES) * len(questions):
        raise ValueError("Missing reading")
    return values


def by_packet(
    orders: dict[str, list[str]], path: Path, allowed: frozenset[str] = ALPHABET
) -> Ratings:
    """Preserve opaque IDs and reader assignments through scoring."""
    values: Ratings = {}
    with path.open(encoding="utf-8") as f:
        if next(f).strip().split() != ["packet", "tag", "letter"]:
            raise ValueError("Wrong rating header")
        for name, tags in sorted(orders.items()):
            for tag in tags:
                row = next(f).split()
                if len(row) != 3 or row[:2] != [name, tag] or row[2] not in allowed:
                    raise ValueError(f"Expected {name}, {tag}, got {row}")
                key = name[0], tag
                if key in values:
                    raise ValueError(f"Duplicate reading for {key}")
                values[key] = row[2]
        if next(f, None) is not None:
            raise ValueError("Unexpected extra reading")
    return values


def judge(root: Path, path: Path, trials: Sequence[Match]) -> dict[Pair, Judgment]:
    """Keep the full reader-by-reader contingency table for each direction."""
    questions = list(items(m.test for m in trials if m.read))
    assigned = read(questions, path)
    roles = {m.test.code: m.test.role for m in trials}
    totals: Counter[tuple[str, str, str, str]] = Counter()
    labels = {}
    for q in questions:
        a, b = (assigned[(r, q.tag)] for r in ROLES)
        if q.key in labels:
            raise ValueError(f"Repeated question {q.key}")
        labels[q.key] = both(a, b)
        totals[(roles[q.test], q.side, a, b)] += 1
    table(
        root / "agreements.tsv",
        "set side a b count",
        ((*k, str(v)) for k, v in sorted(totals.items())),
    )
    return labels


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    merge(args.root, args.output or args.root / "ratings.tsv")
