"""Check disjoint replacements without running the parity search."""

from __future__ import annotations

import sys
from collections import Counter, defaultdict
from itertools import product
from math import prod
from pathlib import Path

type Row = tuple[str, ...]
type Bag = tuple[Row, ...]
type Spec = tuple[int, list[int]]


def absolute(rows: Bag, k: int) -> Counter[tuple[tuple[int, str], ...]]:
    """Take ordered samples of actual positions, including repeats."""
    return Counter(
        pattern for row in rows for pattern in product(enumerate(row), repeat=k)
    )


def relative(rows: Bag, k: int) -> Counter[tuple[str, tuple[tuple[int, str], ...]]]:
    """Anchor in turn at every occurrence, enumerating all other slots."""
    return Counter(
        (origin, pattern)
        for row in rows
        for i, origin in enumerate(row)
        for pattern in product(((j - i, s) for j, s in enumerate(row)), repeat=k - 1)
    )


def flip(rows: Bag, site: int) -> Bag:
    """Exchange the two values at a single column."""
    a, b = sorted({r[site] for r in rows})
    return tuple((*r[:site], b if r[site] == a else a, *r[site + 1 :]) for r in rows)


def check(before: Bag, after: Bag, k: int) -> None:
    """Reject null changes or differing counts with or without boundaries."""
    if (
        len(set(before + after)) != 2 ** (k + 1)
        or len(before) != 2**k
        or len(after) != 2**k
    ):
        raise ValueError("expected distinct changed rows")
    for order in range(1, k + 1):
        if absolute(before, order) != absolute(after, order):
            raise ValueError("absolute counts differ")
        if relative(before, order) != relative(after, order):
            raise ValueError("relative counts differ")


def query(path: Path, changes: list[tuple[Bag, Bag]], row: Row) -> None:
    """Count every full-row fill of a particular first-position hole."""
    with path.open(encoding="utf-8") as source:
        answers = Counter(
            r[0]
            for line in source
            if len(r := line.casefold().split()) == len(row) and tuple(r[1:]) == row[1:]
        )
    for before, after in changes:
        if row in before:
            changed = answers.copy()
            changed.subtract(r[0] for r in before if r[1:] == row[1:])
            changed.update(r[0] for r in after if r[1:] == row[1:])
            print("Tatoeba row 15797", dict(answers), dict(+changed))
            return
    raise ValueError("query outside selection")


def verify(name: str, specs: list[Spec]) -> None:
    """Check presence, count alternatives, and bound independent choices."""
    path = Path("tmp/symbols") / name / "train.txt"
    wanted = {index for _, indices in specs for index in indices}
    with path.open(encoding="utf-8") as source:
        found = {
            i: tuple(line.casefold().split())
            for i, line in enumerate(source)
            if i in wanted
        }
    used: set[Row] = set()
    changes: list[tuple[Bag, Bag]] = []
    for site, indices in specs:
        before = tuple(found[i] for i in indices)
        after = flip(before, site)
        if not used.isdisjoint(before + after):
            raise ValueError("overlapping changes")
        used.update(before + after)
        k = len(indices).bit_length() - 1
        check(before, after, k)
        check(
            tuple(("", *r, " ") for r in before), tuple(("", *r, " ") for r in after), k
        )
        changes.append((before, after))

    if name == "tatoeba":
        query(path, changes, found[15797])
    sizes = {len(r) for r in used}
    with path.open(encoding="utf-8") as source:
        counts = Counter(
            row
            for line in source
            if line.count(" ") + 1 in sizes
            and (row := tuple(line.casefold().split())) in used
        )
    choices: list[int] = []
    observed = Counter[int]()
    for before, after in changes:
        removable = min(counts[r] for r in before)
        reverse = min(counts[r] for r in after)
        if not removable:
            raise ValueError("missing input")
        choices.append(1 + removable + reverse)
        observed[sum(r in counts for r in after)] += 1
        if "--detail" in sys.argv:
            print(
                name, before[0], [counts[r] for r in before], [counts[r] for r in after]
            )
    print(name, len(changes), prod(choices), sorted(observed.items()), flush=True)


def main() -> None:
    """Read the certificates for the requested corpora."""
    specs: dict[str, list[Spec]] = defaultdict(list)
    names = set(sys.argv[1:]) - {"--detail"}
    for line in (
        Path(__file__)
        .with_name("certificates.tsv")
        .read_text(encoding="utf-8")
        .splitlines()
    ):
        name, site, *indices = line.split()
        if not names or name in names:
            specs[name].append((int(site), list(map(int, indices))))
    if not specs.keys() >= names:
        raise ValueError("unknown corpus")
    for name, entries in specs.items():
        verify(name, entries)


if __name__ == "__main__":
    main()
