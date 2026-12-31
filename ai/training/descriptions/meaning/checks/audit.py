"""Recount primary contrasts from raw reader codes and directed lexical records."""

from __future__ import annotations

import argparse
from collections import defaultdict
from pathlib import Path
from typing import TYPE_CHECKING, cast

from ai.training.corpus.encyclopedia import tokenize
from ai.training.corpus.entries.index import objects, string
from ai.training.corpus.entries.lookup import connect, raw
from ai.training.corpus.entries.prepare import DEST
from ai.training.descriptions.meaning.checks.comparisons import ROOT, order
from ai.training.descriptions.meaning.checks.sample import verify

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.corpus.entries.index import Raw
    from ai.training.descriptions.meaning.checks.comparisons import Pair

type Row = tuple[str, ...]


def rows(path: Path) -> Iterator[Row]:
    """Keep internal spaces in expressions and check the number of fields."""
    with path.open(encoding="utf-8") as f:
        n = len(next(f).split())
        for line in f:
            row = tuple(line.rstrip("\n").split("\t"))
            if len(row) != n:
                raise ValueError(f"Bad record in {path}")
            yield row


def original(record: Raw, x: str, y: str, kind: str, sense: int) -> bool:
    """Check the actual JSON object addressed by the stored positive evidence."""
    if (
        string(record, "source")
        or " ".join(string(record, "word").split()).casefold() != x
        or sense < 0
    ):
        return False
    definition = list(objects(record, "senses"))[sense]
    if kind == "synonym":
        return any(
            not string(r, "source")
            and " ".join(string(r, "word").split()).casefold() == y
            for r in objects(definition, "synonyms")
        )
    if kind != "mention" or len(y.replace(" ", "")) < 4:
        return False
    glosses = cast("list[str]", definition.get("glosses", []))
    return any(" " + y + " " in " " + tokenize(g).casefold() + " " for g in glosses)


def verify_source(root: Path, base: Path = DEST) -> None:
    """Inspect a small preselected sample at its original file offsets."""
    with connect(base) as db:
        for kind in ("synonym", "mention"):
            selected = sorted(
                (r for r in rows(root / "evidence.tsv") if r[2] == kind),
                key=lambda r: order("spot", *r),
            )[:24]
            for x, y, k, key, sense in selected:
                if not original(raw(db, int(key)), x, y, k, int(sense)):
                    raise ValueError(f"Unverified raw witness {key} {sense} {k}")
            print(len(selected), kind, "addresses confirmed")


def lexical(root: Path) -> set[Pair]:
    """Check both orientations of every primary dictionary mark."""
    directed = {
        (x, y)
        for x, y, k, *_ in rows(root / "evidence.tsv")
        if k in {"synonym", "mention"}
    }
    possible = directed | {(y, x) for x, y in directed}
    asked = set()
    for x, y, flag, *_ in rows(root / "dictionary.tsv"):
        if int(flag) != int((x, y) in possible):
            raise ValueError("Inconsistent dictionary mark")
        asked.add((x, y))
    if not directed <= (asked | {(y, x) for x, y in asked}):
        raise ValueError("Unassigned dictionary evidence")
    return possible


def close(root: Path, ratings: Path) -> set[Pair]:
    """Resolve two opaque reader labels into the registered close judgment."""
    decisions: dict[str, set[tuple[str, str]]] = defaultdict(set)
    for name, tag, code in rows(ratings):
        decisions[tag].add((name[0], code))
    result = set()
    known = set()
    for tag, _, _, _, x, y, _ in rows(root / "key.tsv"):
        codes = decisions[tag]
        if len(codes) != 2 or {r for r, _ in codes} != {"a", "b"} or tag in known:
            raise ValueError("Repeated or missing reader")
        known.add(tag)
        if all(v[0] in {"S", "N", "L"} for _, v in codes):
            result.add((x, y))
    if known != decisions.keys():
        raise ValueError("Unknown response")
    return result


def verify_totals(path: Path, key: Row, items: list[Row], positive: set[Pair]) -> None:
    """Recompute wins, losses and ties without the ordinary scoring machinery."""
    a = {code for code, _, x, y, *_ in items if (x, y) in positive}
    b = {code for code, _, _, _, r, z, *_ in items if (r, z) in positive}
    n = len(items)
    totals = (n, n, len(a), len(b), len(a - b), len(b - a), n - len(a ^ b))
    found = [r[len(key) :] for r in rows(path) if r[: len(key)] == key]
    if found != ([tuple(map(str, totals))] if n else []):
        raise ValueError(f"Primary comparison disagrees in {path} for {key}")
    print(*key, *totals)


def recount(root: Path, answers: Path, context: Path) -> None:
    """Identify primary cases by membership flags, independent of eligibility code."""
    verify(root)
    verify(root / "context")
    groups = list(rows(root / "comparisons.tsv"))
    eligible = [g for g in groups if g[1] == "rival" and g[6] == "1"]
    conditions = {
        code
        for code, flag, _, _, _, article, *_ in rows(root / "context/requests.tsv")
        if flag == "1" and int(article) >= 0
    }
    verify_totals(
        root / "matching.tsv",
        ("rival", "disjoint", "0", "witness"),
        eligible,
        lexical(root),
    )
    verify_totals(
        root / "readings.tsv",
        ("rival", "reading", "0", "close"),
        [g for g in eligible if g[7] == "1"],
        close(root, answers),
    )
    verify_totals(
        root / "context/scores.tsv",
        ("disputed", "0", "close"),
        [g for g in groups if g[0] in conditions],
        close(root / "context", context),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--ratings", type=Path, required=True)
    parser.add_argument("--context", type=Path, required=True)
    parser.add_argument(
        "--source",
        action="store_true",
        help="Check up to 48 independent lexical file offsets",
    )
    args = parser.parse_args()
    recount(args.root, args.ratings, args.context)
    if args.source:
        verify_source(args.root)
