"""Count observed repeats and missed opportunities under identical screens."""

from __future__ import annotations

import csv
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.prose.free.echo.natural.cache import records
from ai.training.prose.free.echo.natural.cases import ANSWER, Evidence, Flags
from ai.training.prose.free.echo.natural.gather import Author
from ai.training.prose.free.score import write

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.free.score import Panels

type Observations = Iterator[tuple[bytes, Evidence]]


def observed(folder: Path) -> Observations:
    """Use the six IDs as an exact key, ignoring the remainder of each question."""
    for key, value in records(folder):
        yield key[4:28], Evidence(*ANSWER.unpack(value))


def scopes(a: Author) -> list[str]:
    """Keep paragraph shape, overlap and repeated runs separate."""
    tags = ["all", a.kind]
    if a.head:
        tags.append("head")
    if a.kind == "plain" and a.clear:
        tags.append("clear_plain")
        if a.head:
            tags.append("clear_head")
        if a.letters == 6:
            tags.append("clear_letters")
    return tags


def votes(f: Flags) -> dict[str, int]:
    """Count each rule on every opportunity, retaining disagreements."""
    return {
        "pairs": 1,
        **dict(zip(Flags._fields, map(int, f), strict=True)),
        "exact_only": int(f.exact and not f.near),
        "near_only": int(f.near and not f.exact),
        "halves_unseen": int(f.halves and not f.seen),
    }


class Concentration:
    """Count distinct origins and the largest contributions to the repeat total."""

    def __init__(self) -> None:
        """Allocate one table per unit of observation."""
        self.counts: Counter[str] = Counter()
        self.pages: Counter[int] = Counter()
        self.rows: Counter[int] = Counter()
        self.groups: Counter[bytes] = Counter()

    def add(self, a: Author, g: bytes, values: dict[str, int]) -> None:
        """Count every genuine pair, including overlapping ones."""
        self.pages[a.page] += 1
        self.rows[a.row] += 1
        self.groups[g] += 1
        self.counts.update(values)
        self.counts["heads"] += a.head
        self.counts["overlap"] += int(a.d < 6)

    def summary(self) -> Counter[str]:
        """Give the largest and the ten largest contributions per unit."""
        out = self.counts.copy()
        for name, counts in (
            ("articles", self.pages),
            ("rows", self.rows),
            ("sixes", self.groups),
        ):
            out[name] = len(counts)
            out["largest_" + name] = max(counts.values())
            out["ten_" + name] = sum(n for _, n in counts.most_common(10))
        return out


class Matched:
    """Compare nonidentical distance evidence within the same exact G."""

    def __init__(self) -> None:
        """Keep a numerator and denominator for each direction of disagreement."""
        self.groups: dict[bytes, list[int]] = {}

    def add(self, g: bytes, *, exact: bool, hit: bool) -> None:
        """Place an observation in exactly one direction."""
        counts = self.groups.setdefault(g, [0, 0, 0, 0])
        i = 0 if exact else 2
        counts[i] += 1
        counts[i + 1] += int(hit)

    def summary(self) -> Counter[str]:
        """Compare fractions by cross multiplication, one vote per qualifying G."""
        c = Counter(
            sixes=0,
            exact=0,
            exact_hits=0,
            near=0,
            near_hits=0,
            exact_higher=0,
            near_higher=0,
            ties=0,
        )
        for n, x, m, y in self.groups.values():
            if n and m:
                c.update(
                    sixes=1,
                    exact=n,
                    exact_hits=x,
                    near=m,
                    near_hits=y,
                    exact_higher=int(x * m > y * n),
                    near_higher=int(x * m < y * n),
                    ties=int(x * m == y * n),
                )
        return c


class Census:
    """Forecast tables for every eligible pair and each article's first one."""

    def __init__(self, folder: Path) -> None:
        """Start each distance with its full six-real denominator."""
        self.concentration: dict[str, Concentration] = defaultdict(Concentration)
        self.distances: Panels = {}
        with (folder / "opportunities.tsv").open(encoding="ascii") as stream:
            for row in csv.DictReader(stream, delimiter="\t"):
                self.distances[(row["scope"], row["d"])] = Counter(
                    possible=int(row["possible"]),
                    three=0,
                    five=0,
                    repeats=0,
                    seen=0,
                    exact=0,
                    near=0,
                    halves=0,
                    literal=0,
                )
        self.forecasts: Panels = defaultdict(Counter)
        self.last: dict[tuple[str, str], int] = {}
        self.matched = {
            (tag, cut): Matched()
            for tag in ("all", "clear_plain", "head", "clear_head")
            for cut in ("3", "5")
        }

    def add(self, a: Author, g: bytes, e: Evidence) -> None:
        """Separate full positives, other six-real opportunities and early Ends."""
        f = e.flags(a.d)
        values = votes(f)
        values["left"] = int(bool(e.left & (1 << a.d)))
        values["right"] = int(bool(e.right & (1 << a.d)))
        values["varied"] = e.varied
        values["varied_literal"] = e.varied * int(f.literal)
        values["exact_only_new"] = int(f.exact and not f.near and not f.literal)
        result = "short" if a.available < 6 else "repeat" if a.matched == 6 else "other"
        sep = "apart" if a.d >= 6 else "overlap"
        for tag in scopes(a):
            if a.matched == 6:
                self.concentration[tag].add(a, g, values)
            c = self.distances.get((tag, str(a.d)))
            if c is not None and a.available == 6:
                c["three"] += int(a.d >= 3)
                c["five"] += int(a.matched >= 5)
                if a.matched == 6:
                    c.update(
                        repeats=1,
                        seen=int(f.seen),
                        exact=int(f.exact),
                        near=int(f.near),
                        halves=int(f.halves),
                        literal=int(f.literal),
                    )
            for k in (3, 5):
                if a.d + k < 6 or a.matched < k:
                    continue
                key = tag, str(k)
                asked = e.three if k == 3 else e.five
                tally = self.forecasts[(*key, sep, result)]
                tally.update(values)
                tally["asked"] += asked
                tally["near_only_asked"] += values["near_only"] * asked
                if sep == "apart" and a.available == 6:
                    if self.last.get(key) != a.page:
                        self.last[key] = a.page
                        first = self.forecasts[(*key, "first", result)]
                        first.update(values)
                        first["asked"] += asked
                        first["near_only_asked"] += values["near_only"] * asked
                    if f.near != f.exact and key in self.matched:
                        self.matched[key].add(g, exact=f.exact, hit=a.matched == 6)

    def save(self, folder: Path) -> None:
        """Write the denominators, marginal checks and paired contrasts."""
        concentration: Panels = {
            (k,): v.summary() for k, v in self.concentration.items()
        }
        write(concentration, folder / "repeated.tsv", ("scope",))
        write(self.distances, folder / "distances.tsv", ("scope", "d"))
        write(
            self.forecasts,
            folder / "forecasts.tsv",
            ("scope", "known", "selection", "result"),
        )
        matched: Panels = {k: v.summary() for k, v in self.matched.items()}
        write(matched, folder / "matched.tsv", ("scope", "known"))


def drafts(folder: Path, observations: Observations) -> None:
    """Publish every pair for cross-checking the independent online lookup."""
    counts: Panels = defaultdict(Counter)
    previous = None
    with (
        (folder / "drafts.tsv").open(encoding="ascii") as data,
        (folder / "repeats.tsv").open("w", encoding="ascii") as out,
    ):
        print(
            "sample",
            "n",
            "method",
            "start",
            "d",
            *Flags._fields,
            *("h_" + k for k in Flags._fields),
            "row_kind",
            "letters",
            sep="\t",
            file=out,
        )
        for line, (_, e) in zip(data, observations, strict=True):
            fields = line.split()
            sample, n, method = fields[:3]
            path = int(fields[7])
            t = e.flags(int(fields[4]))
            h = Flags(*(bool(int(x)) for x in fields[8:]))
            print(
                *fields[:5],
                *map(int, t),
                *map(int, h),
                *fields[5:7],
                sep="\t",
                file=out,
            )
            key = sample, n, method
            scopes = ("all", "first") if previous != key else ("all",)
            previous = key
            for source, flags in (("T", t), ("H", h), ("either", t.either(h))):
                values = votes(flags)
                values["on_path"] = path
                values["on_path_exact"] = int(flags.exact) * path
                for scope in scopes:
                    counts[(sample, method, scope, source)].update(values)
    write(counts, folder / "support.tsv", ("sample", "method", "scope", "source"))


def summarize(folder: Path) -> None:
    """Read the authors first, followed by issued drafts in the same query file."""
    observations = observed(folder)
    census = Census(folder)
    with (folder / "authors.tsv").open(encoding="ascii") as stream:
        for line in stream:
            g, e = next(observations)
            census.add(Author.parse(line), g, e)
    census.save(folder)
    drafts(folder, observations)
