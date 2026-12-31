"""Reconstruct the held-out destination comparison from displays and frozen scores."""

from __future__ import annotations

import argparse
from collections import defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, groupby, product
from operator import itemgetter
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.revisions.meaning.recheck.compare import LAYOUTS, winner
from ai.training.revisions.meaning.recheck.dictionary import Counts, Support

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator, Sequence

type Scores = tuple[int, ...]
type Open = dict[tuple[str, str], list[int]]
type Panels = dict[str, dict[int, Counts]]
METHODS = {"arcs": "pages", "pathways": "third"}
PANELS = {"all", "strict", "replicated", "fresh", "disjoint"}


class Reference(NamedTuple):
    """One destination with the complete set of eligible witnessing articles."""

    target: int
    witnesses: set[int]


type References = dict[int, Reference]


def resolve(lines: Iterable[str]) -> References:
    """Require one nonzero target across all records, even in repeated paragraphs."""
    targets: dict[int, set[int]] = defaultdict(set)
    articles: dict[int, set[int]] = defaultdict(set)
    for line in lines:
        word, page, article, eligible = map(int, line.split())
        if min(word, article) < 1 or page < 0 or eligible not in {0, 1}:
            raise ValueError(f"Invalid display {line!r}")
        targets[word].add(page)
        if eligible:
            articles[word].add(article)
    return {
        word: Reference(next(iter(targets[word])), pages)
        for word, pages in articles.items()
        if len(targets[word]) == 1 and 0 not in targets[word]
    }


def independent(*witnesses: set[int]) -> bool:
    """Apply Hall's condition to every subset of the two or three spellings."""
    for size in range(1, len(witnesses) + 1):
        for part in combinations(witnesses, size):
            if all(len(p) < size for p in part) and len(set().union(*part)) < size:
                return False
    return True


def relation(links: References, x: int, y: int) -> bool | None:
    """Keep different targets separate from an uncheckable pair."""
    if x not in links or y not in links:
        return None
    a, b = links[x], links[y]
    if not independent(a.witnesses, b.witnesses):
        return None
    return a.target == b.target


def records(path: Path, archive: str) -> Iterator[Scores]:
    """Read the two support columns for each inventory."""
    layout = LAYOUTS[archive]
    with (path / "train" / f"{archive}.scores").open("rb") as source:
        while block := source.read(layout.size * 8192):
            yield from layout.iter_unpack(block)


def open_choices(
    rows: list[Scores], method: str, now: References, prior: References, totals: Open
) -> None:
    """Choose before checking labels, allowing any uncheckable option to win."""
    x = rows[0][0]
    for group, pool in (("broad", rows), ("strict", [r for r in rows if r[2] & 32])):
        if not pool:
            continue
        for rule, column in ((method, 3), ("signed", 4)):
            y = winner(pool, column)
            label = relation(now, x, y)
            fresh = label is not None and relation(prior, x, y) is None
            for scope in (group, group + "_multiple") if len(pool) > 1 else (group,):
                counts = totals[(scope, rule)]
                counts[0] += 1
                counts[1] += bool(y)
                counts[2] += label is not None
                counts[3] += label is True
                counts[4] += label is False
                counts[5] += fresh
                counts[6] += fresh and label is True


def trials(
    rows: Sequence[Scores], now: References
) -> Iterator[tuple[Support, Support]]:
    """Compare each same-page partner with each different-page partner."""
    x = rows[0][0]
    same: list[Support] = []
    other: list[Support] = []
    for _, y, flags, strength, signed in rows:
        label = relation(now, x, y)
        if label is not None:
            (same if label else other).append(
                Support(y, strength, signed, bool(flags & 32))
            )
    for a, b in product(same, other):
        if independent(*(now[k].witnesses for k in (x, a.partner, b.partner))):
            yield a, b


def evaluate(
    data: Iterable[Scores], method: str, now: References, prior: References
) -> tuple[Panels, Open]:
    """Save individual origins, including a greedy panel with no repeated spellings."""
    groups: Panels = defaultdict(dict)
    totals: Open = defaultdict(lambda: [0] * 7)
    ranked: list[tuple[bytes, int, Support, Support]] = []
    previous = 0
    for x, choices in groupby(data, key=itemgetter(0)):
        rows = list(choices)
        if x <= previous or len({r[1] for r in rows}) != len(rows):
            raise ValueError(f"Unexpected source order or duplicate candidate for {x}")
        previous = x
        open_choices(rows, method, now, prior, totals)
        if x not in now:
            continue
        for a, b in trials(rows, now):
            terms = x, a.partner, b.partner
            groups["all"].setdefault(x, Counts()).add(a, b)
            if a.apart and b.apart:
                groups["strict"].setdefault(x, Counts()).add(a, b)
            if all(len(now[k].witnesses) >= 2 for k in terms):
                groups["replicated"].setdefault(x, Counts()).add(a, b)
            if all(relation(prior, x, k) is None for k in terms[1:]):
                groups["fresh"].setdefault(x, Counts()).add(a, b)
            i, j = sorted(terms[1:])
            key = sha256(f"replacement/{x}/{i}/{j}".encode("ascii")).digest()
            ranked.append((key, x, a, b))
    used: set[int] = set()
    for _, x, a, b in sorted(ranked):
        terms = x, a.partner, b.partner
        if used.isdisjoint(terms):
            groups["disjoint"].setdefault(x, Counts()).add(a, b)
            used.update(terms)
    return groups, totals


def summarize(origins: dict[int, Counts], *, control: bool) -> tuple[int | str, ...]:
    """Retain raw counts and round the equally weighted mean only at the end."""
    rows = origins.values()
    size = sum(c.total for c in rows)
    wins = sum(c.signed_wins if control else c.wins for c in rows)
    ties = sum(c.signed_ties if control else c.ties for c in rows)
    values = [c.average(control=control) for c in rows]
    percent = 100 * sum(values, Fraction()) / len(values)
    differences = [
        v - c.average(control=True) for v, c in zip(values, rows, strict=True)
    ]
    return (
        len(rows),
        size,
        wins,
        ties,
        size - wins - ties,
        f"{float(percent):.4f}",
        sum(d > 0 for d in differences),
        sum(d < 0 for d in differences),
    )


def issue(path: Path) -> None:
    """Save independent counts before reading the reference scores."""
    folder = path / "recheck"
    folder.mkdir(exist_ok=True)
    with (path / "dev.displays").open(encoding="ascii") as dev:
        prior = resolve(dev)
    with (path / "test.displays").open(encoding="ascii") as test:
        now = resolve(test)
    print("Resolved spellings", len(prior), "development", len(now), "test")
    for archive, method in METHODS.items():
        groups, totals = evaluate(records(path, archive), method, now, prior)
        with (folder / f"test.{archive}.open").open("w", encoding="ascii") as out:
            for key, counts in sorted(totals.items()):
                print(*key, *counts, file=out)
        with (
            (folder / f"test.{archive}.origins").open("w", encoding="ascii") as details,
            (folder / f"test.{archive}.choices").open("w", encoding="ascii") as summary,
        ):
            for panel, origins in sorted(groups.items()):
                for word, c in sorted(origins.items()):
                    print(
                        panel,
                        word,
                        c.total,
                        c.wins,
                        c.ties,
                        c.signed_wins,
                        c.signed_ties,
                        file=details,
                    )
                for rule in (method, "signed"):
                    counts = summarize(origins, control=rule == "signed")
                    print(panel, rule, *counts, file=summary)


def compare(path: Path) -> None:
    """Compare all fields and detect missing or unexpected rows in either table."""
    for archive, method in METHODS.items():
        for kind in ("open", "choices"):
            filename = f"test.{archive}.{kind}"
            expected = (
                (path / "recheck" / filename).read_text(encoding="ascii").splitlines()
            )
            actual = []
            with (path / filename).open(encoding="ascii") as main:
                next(main)
                for row in main:
                    group, rule, *_ = row.split()
                    if rule in {method, "signed"} and (
                        kind == "open" or group in PANELS
                    ):
                        actual.append(row.strip())
            if not expected or sorted(actual) != sorted(expected):
                diff = sorted(set(expected) ^ set(actual))
                raise ValueError(f"{filename} disagrees: {diff}")
            print(filename, len(expected), "rows matched")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("issue", "compare"))
    parser.add_argument("path", type=Path)
    args = parser.parse_args()
    (issue if args.action == "issue" else compare)(args.path)
