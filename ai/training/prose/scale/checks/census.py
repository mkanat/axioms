"""Recount literal evidence from the original articles, with no posting lists."""

from __future__ import annotations

import argparse
import csv
import subprocess
from array import array
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import mapped
from ai.training.prose.run import compile_program, home
from ai.training.prose.scale.checks.claims import Claim, Contest
from ai.training.prose.scale.checks.cohort import TAGS

if TYPE_CHECKING:
    from collections.abc import Iterator


class Support(NamedTuple):
    """One exact placement set, including source order for tied votes."""

    sites: int
    pages: int
    first: int

    def beats(self, other: Support) -> bool:
        """Prefer more sites, then the earliest address in the original text."""
        return (self.sites, -self.first) > (other.sites, -other.first)


class Census:
    """Aggregate the ten disjoint strata into any of the eleven original draws."""

    def __init__(self, folder: Path) -> None:
        """Check that every interval request received exactly one count row."""
        self.data: array[int] = array("I")
        with (
            (folder / "queries.txt").open(encoding="ascii") as queries,
            (folder / "counts.tsv").open(encoding="ascii") as rows,
        ):
            for i, (_, line) in enumerate(zip(queries, rows, strict=True)):
                key, *counts = map(int, line.split())
                if key != i or len(counts) != 30:
                    raise ValueError("Census order changed")
                for j in range(0, 30, 3):
                    s, p, f = counts[j : j + 3]
                    if not ((1 <= p <= s and f >= 2) or s == p == f == 0):
                        raise ValueError("Invalid occurrence support")
                self.data.extend(counts)

    def count(self, slot: int, tag: str) -> Support:
        """Count an article in exactly one stratum. Both sites and articles add."""
        if slot < 0 or 30 * slot >= len(self.data):
            raise ValueError(("Unknown question", slot))
        if tag == "full":
            first, last = 0, 10
        else:
            end = TAGS.index(tag)
            first, last = end - end % 5, end + 1
        start = 30 * slot + 3 * first
        stop = 30 * slot + 3 * last
        d = self.data
        return Support(
            sum(d[start:stop:3]),
            sum(d[start + 1 : stop : 3]),
            min((v for v in d[start + 2 : stop : 3] if v), default=0),
        )


def expected(goal: int, n: int) -> bool:
    """Use -1 for positive support, -2 to leave a quantity unrestricted."""
    return goal == -2 or (goal == -1 and n > 0) or goal == n


class Locations:
    """Translate a recorded compact address to an absolute address in full text."""

    def __init__(self, base: Path) -> None:
        """Use article identities and paragraph offsets, independent of the posting order."""
        self.starts = memoryview(mapped(base / "links/index/starts")).cast("I")
        self.pages = memoryview(mapped(base / "prose/train/pages")).cast("I")
        self.draws: dict[
            str, tuple[memoryview[int], memoryview[int], memoryview[int]]
        ] = {}
        for tag in TAGS:
            root = base / "prose/scale" / tag
            self.draws[tag] = (
                memoryview(mapped(root / "links/index/starts")).cast("I"),
                memoryview(mapped(root / "prose/train/pages")).cast("I"),
                memoryview(mapped(root / "prose/train/original")).cast("I"),
            )

    def absolute(self, tag: str, index: int) -> int:
        """Recover page, row within page, and position within row."""
        if tag == "full":
            return index
        starts, pages, ids = self.draws[tag]
        row = bisect_right(starts, index) - 1
        if row < 0 or row >= len(pages) or index >= starts[row + 1] - 1:
            raise ValueError((tag, index, "Bad projected address"))
        page = pages[row]
        source = ids[page]
        original = bisect_left(self.pages, source) + row - bisect_left(pages, page)
        if self.pages[original] != source:
            raise ValueError((tag, index, "Different original article"))
        return self.starts[original] + (index - starts[row])


def verify_claims(data: Census, folder: Path, where: Locations) -> None:
    """Match exact width, sites, article support and votes on the fixed spread."""
    counts: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    with (folder / "claims.tsv").open(encoding="ascii") as f:
        for line in f:
            n, k, what, i, s, p, begin = line.split()
            claim = Claim(int(n), k, what, int(i), int(s), int(p), int(begin))
            evidence = data.count(claim.pattern, k)
            if not expected(claim.sites, evidence.sites) or not expected(
                claim.pages, evidence.pages
            ):
                raise ValueError(("Placement mismatch", claim, evidence))
            if claim.begin and where.absolute(k, claim.begin) != evidence.first:
                raise ValueError(("First occurrence mismatch", claim, evidence))
            total = counts[(k, what)]
            total["origins"] += int(bool(claim.begin))
            total["checked"] += 1
            total["sites"] += evidence.sites
            total["pages"] += evidence.pages
    save(counts, folder / "claims_checked.tsv", ("draw", "question"))


def contests(folder: Path) -> Iterator[Contest]:
    """Recover eligibility for every newly elected full reply."""
    with (folder / "contests.tsv").open(encoding="ascii") as f:
        for line in f:
            n, panel, kind, *rest = line.split()
            yield Contest(int(n), panel, kind, *map(int, rest))


def election(data: Census, c: Contest) -> Counter[str]:
    """Recreate the order of the rival proposals at the first decisive step."""
    active = (c.a >= 0, c.b >= 0)
    if (
        active
        != {
            "whole": (True, True),
            "third": (True, True),
            "leave_a": (True, False),
            "leave_b": (False, True),
        }[c.kind]
    ):
        raise ValueError(c)
    pooled = data.count(c.pooled, "full")
    tie = option_tie = False
    for key, other in (("a2", c.a), ("b2", c.b)):
        if other < 0:
            continue
        candidate = data.count(other, key)
        new = data.count(c.pooled, key)
        if not candidate.beats(new):
            raise ValueError(("Not preferred in half", c, key, candidate, new))
        option_tie |= candidate.sites == new.sites
        rival = data.count(other, "full")
        if not pooled.beats(rival):
            raise ValueError(("Not preferred when pooled", c, key, pooled, rival))
        tie |= pooled.sites == rival.sites
    a, b = data.count(c.pooled, "a2"), data.count(c.pooled, "b2")
    if (active[1] and not a.sites) or (active[0] and not b.sites):
        raise ValueError(("Missing necessary support", c, a, b))
    left, right = data.count(c.complete, "a2"), data.count(c.complete, "b2")
    if left.sites > a.sites or right.sites > b.sites or not (left.sites or right.sites):
        raise ValueError(("Invalid complete support", c, left, right))
    both = bool(left.sites and right.sites)
    return Counter(
        {
            "n": 1,
            "pooled_tie": int(tie),
            "half_tie": int(option_tie),
            "shared_at_split": int(bool(a.sites and b.sites)),
            "shared_complete": int(both),
            "complete_only_a": int(not right.sites),
            "complete_only_b": int(not left.sites),
            "through_right": c.hit,
            "shared_through_right": int(both and c.hit),
            "six": c.six,
            "six_right": c.six * c.hit,
            "shared_six": int(both and c.six),
            "shared_six_right": int(both and c.six and c.hit),
        }
    )


def save(
    counts: dict[tuple[str, str], Counter[str]], path: Path, header: tuple[str, str]
) -> None:
    """Write each combination with all zero and positive counts included."""
    with path.open("w", encoding="ascii", newline="") as f:
        rows = csv.writer(f, delimiter="\t", lineterminator="\n")
        keys = list(next(iter(counts.values())))
        rows.writerow([*header, *keys])
        for pair, c in sorted(counts.items()):
            if c.keys() != set(keys):
                raise ValueError("Different observations")
            rows.writerow([*pair, *(c[k] for k in keys)])


def recover(folder: Path, base: Path) -> None:
    """Check the independently counted occurrences against all preselected cases."""
    data = Census(folder)
    verify_claims(data, folder, Locations(base))
    counts: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    for c in contests(folder):
        row = election(data, c)
        counts[(c.panel, c.kind)].update(row)
        if c.kind != "whole":
            counts[(c.panel, "column")].update(row)
        if c.kind == "third":
            counts[(c.panel, "initial" if not c.index else "later")].update(row)
    with (folder / "checked.tsv").open(encoding="ascii") as f:
        for record in csv.DictReader(f, delimiter="\t"):
            part = record["sample"]
            for k, v in (
                ("whole", "new_whole"),
                ("column", "new_column"),
                ("third", "third"),
                ("later", "third_later"),
            ):
                if counts.get((part, k), Counter())["n"] != int(record[v]):
                    raise ValueError(("Contest coverage", part, k))
    save(counts, folder / "decisive.tsv", ("sample", "kind"))


def run(base: Path, split: str, *, reuse: bool) -> None:
    """Count all placements by a single scan, or just recheck the saved counts."""
    folder = base / "prose" / "scale" / "checks" / split
    if not reuse:
        binary = compile_program("scale/checks/count", base)
        with TemporaryDirectory(dir=folder) as tmp:
            counts = Path(tmp) / "counts"
            subprocess.run([binary, base, folder / "queries.txt", counts], check=True)
            counts.replace(folder / "counts.tsv")
    recover(folder, base)
    print((folder / "decisive.tsv").read_text(encoding="ascii"), end="")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--reuse", action="store_true")
    args = parser.parse_args()
    run(home(pilot=args.pilot), args.split, reuse=args.reuse)
