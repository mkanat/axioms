"""Reconstruct every ordinary sample membership from raw development pages."""

from __future__ import annotations

from itertools import groupby, pairwise
from operator import itemgetter
from struct import Struct
from typing import TYPE_CHECKING, NamedTuple

from ai.training.revisions.meaning.positions import DATA, END, PAIRS, START, windows

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

type Frame = tuple[str, str, str, str]
type Sample = dict[int, Frame]
MASK = 2**64 - 1


def order(page: int) -> int:
    """Apply the deterministic page order with unsigned arithmetic."""
    z = page + 0x9E3779B97F4A7C15
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & MASK
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & MASK
    return z ^ (z >> 31)


class Expected(NamedTuple):
    """Emitted term sample, total exposure and last retained page priority."""

    total: int
    rows: Sample
    cutoff: int


def expected(folder: Path) -> dict[int, Expected]:
    """Read the counted occurrences and test every page limit."""
    positions = (folder / "forms").read_text(encoding="utf-8").splitlines()
    ranges = Struct("<2I").iter_unpack((folder / "ranges").read_bytes())
    sample = Struct("<5I").iter_unpack((folder / "samples").read_bytes())
    result: dict[int, Expected] = {}
    for k, ((a, total), (b, _)) in enumerate(pairwise(ranges)):
        rows: Sample = {}
        for _ in range(a, b):
            page, u, v, w, z = map(int, next(sample))
            rows[page] = (positions[u], positions[v], positions[w], positions[z])
        if len(rows) != min(64, total) or len(rows) != b - a:
            raise ValueError("Incorrect sample size")
        cutoff = max(map(order, rows)) if total >= 64 else MASK
        result[k] = Expected(total, rows, cutoff)
    if next(sample, None) is not None:
        raise ValueError("Unaddressed ordinary usage")
    return result


def articles(excluded: set[int]) -> Iterator[tuple[int, str]]:
    """Read all unchanged paragraphs on articles without contributing exchanges."""
    with (PAIRS / "dev.pairs.tsv").open(encoding="utf-8") as rows:
        for line in rows:
            key, _, _, _, old, new = line.removesuffix("\n").split("\t")
            if old == new and int(key) not in excluded:
                yield int(key), old.casefold()


def check(folder: Path) -> None:
    """Read all possible widths in every row to check prevalence and priority."""
    rows = expected(folder)
    names = (folder / "centers").read_text(encoding="utf-8").splitlines()
    ids = {tuple(term.split()): i for i, term in enumerate(names)}
    skip = {row.page for row in windows(folder) if row.flags}
    counts = [0] * len(ids)
    seen: set[int] = set()
    matches = 0
    for page, group in groupby(articles(skip), key=itemgetter(0)):
        if page in seen:
            raise ValueError("Noncontiguous article")
        seen.add(page)
        found: set[int] = set()
        rank = order(page)
        for _, line in group:
            words = ("", START, *line.split(" "), END, "")
            for a in range(2, len(words) - 2):
                for b in (a + 1, a + 2, a + 3):
                    i = ids.get(words[a:b])
                    if not i or i in found:
                        continue
                    found.add(i)
                    counts[i] += 1
                    if rank > rows[i].cutoff:
                        continue
                    witness = (*words[a - 2 : a], *words[b : b + 2])
                    if rows[i].rows.pop(page) != witness:
                        raise ValueError("Incorrect first ordinary position")
                    matches += 1
    for i, n in enumerate(counts):
        if n != rows[i].total or rows[i].rows:
            raise ValueError("Missing or excess pages")
    print("ordinary pages exposures sampled", len(seen), sum(counts), matches)


if __name__ == "__main__":
    check(DATA / "dev")
