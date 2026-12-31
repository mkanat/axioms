"""Check each of two matched partners against new observed uses of a common term."""

from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import dataclass
from typing import TYPE_CHECKING

from ai.training.revisions.meaning.offsets.contrasts import order, selected
from ai.training.revisions.meaning.offsets.inventory import DIR, SOURCE, read
from ai.training.revisions.meaning.offsets.panels import blocked, words
from ai.training.revisions.meaning.offsets.positions import Forecast, occupied

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.revisions.meaning.blind import Duel
    from ai.training.revisions.meaning.check_matrix import Visits
    from ai.training.revisions.meaning.offsets.positions import Cells

type Key = tuple[str, int]


def uses(split: str) -> dict[int, Visits]:
    """Restore each origin's independently sampled held-out articles."""
    result: dict[int, Visits] = defaultdict(dict)
    with (DIR / (split + ".uses")).open(encoding="ascii") as f:
        for line in f:
            x, page, _, _, a, b, c, d = map(int, line.split())
            if page in result[x] or len(result[x]) >= 64:
                raise ValueError("Repeated or excess article")
            result[x][page] = (a, b, c, d)
    return result


def disjoint(
    items: dict[Key, Duel], sources: dict[int, Visits], names: list[str]
) -> dict[Key, Cells]:
    """Disallow repeated constituents and pages within each role."""
    articles = {e.line: e.page for e in read()}
    reserved: dict[str, set[int]] = defaultdict(set)
    terms: dict[str, set[str]] = defaultdict(set)
    out: dict[Key, Cells] = {}
    for d in sorted(items.values(), key=order):
        pages = reserved[d.role]
        used = terms[d.role]
        labels = words(d, names)
        original = {articles[d.first], articles[d.second]}
        if not used.isdisjoint(labels) or not pages.isdisjoint(original):
            continue
        available = sources[d.x].keys() - pages
        if not available:
            continue
        out[(d.role, d.x)] = occupied(sources[d.x][i] for i in available)
        pages.update(available)
        pages.update(original)
        used.update(labels)
    return out


@dataclass(slots=True)
class Tally:
    """Each original spelling casts one vote, irrespective of exposure."""

    n: int = 0
    wins: int = 0
    ties: int = 0
    losses: int = 0
    offered_a: int = 0
    offered_b: int = 0
    found_a: int = 0
    found_b: int = 0

    def see(self, claim: Forecast, text: Cells) -> None:
        """Compare unique confirmed positions at the same use of X."""
        a, b = len(claim.first & text), len(claim.second & text)
        self.n += 1
        self.wins += a > b
        self.ties += a == b
        self.losses += b > a
        self.offered_a += len(claim.first)
        self.offered_b += len(claim.second)
        self.found_a += a
        self.found_b += b

    def row(self) -> str:
        """Retain opportunity counts and the unconditioned percentage."""
        pct = 100 * (self.wins + self.ties / 2) / self.n
        return f"{self.n} {self.wins} {self.ties} {self.losses} {pct:.4f} {self.offered_a} {self.offered_b} {self.found_a} {self.found_b}"


class Evaluation:
    """Prepare reusable checks without consulting blind readings."""

    def __init__(self, split: str) -> None:
        """Remove panel overlap and preserve the original units."""
        sources = uses(split)
        self.all = {x: occupied(v.values()) for x, v in sources.items()}
        self.items = {(d.role, d.x): d for group in selected().values() for d in group}
        self.names = (SOURCE / "centers").read_text(encoding="utf-8").splitlines()
        eligible: dict[Key, Duel] = {}
        with (DIR / "positions").open(encoding="ascii") as f:
            for line in f:
                role, x, _, _, n, _, method = line.partition("\t")[0].split()
                k = (role, int(x))
                if method == "new" and int(n) >= 8 and int(x) in sources:
                    eligible[k] = self.items[k]
        self.alone = disjoint(eligible, sources, self.names)
        _, self.used = blocked(split, self.names)
        with (DIR / (split + ".panels") / "key").open(encoding="ascii") as f:
            for row in f:
                for i in row.split()[2:5]:
                    self.used.update(self.names[int(i)].split())
        self.events = {e.line: e for e in read()}

    def slices(self, claim: Forecast) -> Iterator[tuple[str, Cells]]:
        """Keep comparisons with two unique full source samples separate."""
        k = claim.role, claim.x
        d = self.items[k]
        if (d.y, d.z) != (claim.y, claim.z):
            raise ValueError("Incorrect partners")
        if d.x not in self.all or claim.n < 8:
            return
        text = self.all[d.x]
        yield "all", text
        if claim.complete:
            yield "full", text
        if k in self.alone:
            yield "disjoint", self.alone[k]
        if self.used.isdisjoint(words(d, self.names)):
            yield "outside_readings", text
        event = self.events[d.first]
        yield "before" if event.x == d.x else "after", text
        if event.start and not event.end:
            yield "start_only", text
        if event.end and not event.start:
            yield "end_only", text
        if event.start and event.end:
            yield "both", text


def report(split: str) -> str:
    """Report all planned projections by article and origin restrictions."""
    study = Evaluation(split)
    groups: dict[tuple[str, str, str], Tally] = defaultdict(Tally)
    with (DIR / "positions").open(encoding="ascii") as f:
        for line in f:
            claim = Forecast.parse(line)
            for label, observations in study.slices(claim):
                groups[(claim.role, label, claim.method)].see(claim, observations)
    rows = [
        "role scope method n wins ties losses pct first_offered second_offered first_confirmed second_confirmed"
    ]
    for (role, label, method), tally in sorted(groups.items()):
        rows.append(f"{role} {label} {method} {tally.row()}")
    return "\n".join(rows) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    split = parser.parse_args().split
    (DIR / (split + ".txt")).write_text(report(split), encoding="ascii")
