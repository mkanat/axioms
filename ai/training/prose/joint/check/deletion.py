"""Repeat selected primary votes without the winning address or its entire article."""

from __future__ import annotations

import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from itertools import chain
from struct import Struct
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.joint.check.collect import Corpus, words
from ai.training.prose.joint.check.mirror import Comparison, triggered
from ai.training.prose.joint.check.orders import sample
from ai.training.prose.joint.check.replay import (
    WIDTH,
    Record,
    extent,
    offers,
    verdict,
)
from ai.training.prose.joint.check.sample import Inventory

if TYPE_CHECKING:
    from collections.abc import Iterable

    from ai.training.prose.joint.check.orders import Query
    from ai.training.prose.joint.check.replay import Offer

ROW = Struct("<22I")
EXCLUSIONS = ("site", "article")


class Articles(NamedTuple):
    """Map sparse training addresses to their complete article intervals."""

    starts: memoryview[int]
    owner: memoryview[int]

    def locate(self, site: int) -> tuple[int, range]:
        """Include End itself and exclude the next paragraph's first word."""
        if (
            len(self.starts) != len(self.owner) + 1
            or not self.starts[0] <= site < self.starts[-1]
        ):
            raise ValueError("Invalid training placement")
        index = bisect_right(self.starts, site) - 1
        key = self.owner[index]
        first = bisect_left(self.owner, key, hi=index)
        stop = bisect_right(self.owner, key, lo=index)
        return key, range(self.starts[first], self.starts[stop])


class Placement(NamedTuple):
    """One legal observation with its original priority."""

    address: int
    mass: str
    rank: int


def placements(rows: Iterable[Offer]) -> list[Placement]:
    """Count matches beyond X and the consecutive run before the opening."""
    return [
        Placement(r.address, r.mass, WIDTH * len(r.matches) + extent(r.matches))
        for r in rows
    ]


class Result(NamedTuple):
    """Remaining support for the old choice and the winner of the new ballot."""

    removed: int
    remaining: int
    retained: int
    y: int
    winner: Record

    def packed(self) -> tuple[int, ...]:
        """Keep votes and addresses as well as the issued next Mass."""
        return self.removed, self.remaining, self.retained, self.y, *self.winner

    @classmethod
    def parse(cls, values: tuple[int, ...]) -> Result:
        """Read one exclusion record."""
        return cls(values[0], values[1], values[2], values[3], Record(*values[4:]))

    def reply(self, width: int, old: int) -> int:
        """Return One whenever the new choice does not pass."""
        return self.y if triggered(self.winner.rank, width) else old


def omit(q: Query, rows: list[Placement], removed: range) -> Result:
    """Exclude placements before comparing ranks, including previously losing rows."""
    keep = [r for r in rows if r.address not in removed]
    best = max((r.rank for r in keep), default=0)
    surviving = [(r.mass, r.address) for r in keep if r.rank == best and best > 0]
    winner = verdict(surviving)._replace(rank=best)
    mass = next((x for x, i in surviving if i == winner.address), "")
    retained = sum(
        r.rank == q.ordinary.rank and int(r.mass or 0) == q.primary for r in keep
    )
    return Result(len(rows) - len(keep), len(keep), retained, int(mass or 0), winner)


def issue(source: Corpus) -> None:
    """Write both exclusions for the original sample without reading author answers."""
    training = Articles(
        words(source.root / "links" / "index" / "starts"),
        words(source.prose / "train" / "pages"),
    )
    inventory = Inventory(source)
    with (source.work / "deletions").open("wb") as out:
        for q in sample(source):
            entries = inventory.sites(q.prefix[-q.distance])
            rows = placements(offers(tuple(map(str, q.prefix)), q.distance, entries))
            base = omit(q, rows, range(0))
            if (base.winner, base.y) != (q.ordinary, q.primary):
                raise ValueError(f"Different initial vote at cut {q.n}")
            chosen = q.ordinary.address
            article, span = training.locate(chosen)
            site = omit(q, rows, range(chosen, chosen + 1))
            whole = omit(q, rows, span)
            out.write(ROW.pack(q.n, article, *site.packed(), *whole.packed()))


class Case(NamedTuple):
    """Verify and compare the two votes at one cut."""

    q: Query
    source_article: int
    site: Result
    article: Result

    @classmethod
    def parse(cls, q: Query, row: tuple[int, ...]) -> Case:
        """Require the winning occurrence to support the original rank and answer."""
        n, key = row[:2]
        site = Result.parse(row[2:12])
        page = Result.parse(row[12:])
        if (
            q.n != n
            or site.removed != 1
            or page.removed < 1
            or site.remaining + 1 != page.remaining + page.removed
        ):
            raise ValueError("Inconsistent exclusion sizes")
        if (
            site.retained != q.ordinary.votes - 1
            or site.retained < page.retained
            or page.winner.rank > site.winner.rank
            or site.winner.rank > q.ordinary.rank
        ):
            raise ValueError("Inconsistent surviving observations")
        return cls(q, key, site, page)

    def groups(self) -> list[str]:
        """Keep the three support groups disjoint, with ordinary ties separate."""
        support = "single"
        if self.site.retained:
            support = "across" if self.article.retained else "within"
        groups = ["all", support]
        if self.q.ordinary.tie:
            groups.append("tied")
        return groups

    def choices(self, old: int) -> dict[str, int]:
        """Compare accepting a new winner and asking the old winner to survive."""
        y = self.q.primary
        if y == old:
            raise ValueError("Missing primary change")
        site, page = (
            self.site.reply(self.q.width, old),
            self.article.reply(self.q.width, old),
        )
        return {
            "remove_site": site,
            "remove_article": page,
            "two_sites": y if self.site.retained else old,
            "two_articles": y if self.article.retained else old,
            "still_site": y if site == y else old,
            "still_article": y if page == y else old,
        }


def status(q: Query, vote: Result, old: int) -> Counter[str]:
    """Distinguish silence, failure, direct continuation of One and a new rival."""
    passed = triggered(vote.winner.rank, q.width)
    same = passed and vote.y == q.primary
    lower = vote.winner.rank < q.ordinary.rank
    return Counter(
        removed=vote.removed,
        supported=int(vote.retained > 0),
        lower=int(lower),
        none=int(not vote.remaining),
        silent=int(bool(vote.remaining) and not vote.winner.address),
        weak=int(bool(vote.winner.address) and not passed),
        one=int(passed and old == vote.y),
        same=int(same),
        lower_same=int(same and lower),
        rival=int(passed and not same and old != vote.y),
    )


@dataclass
class Group:
    """Compare deletions on identical openings within each support condition."""

    n: int = 0
    pages: set[int] = field(default_factory=set)
    origins: set[int] = field(default_factory=set)
    details: dict[str, Counter[str]] = field(
        default_factory=lambda: defaultdict(Counter)
    )
    scores: dict[str, Comparison] = field(
        default_factory=lambda: defaultdict(Comparison)
    )
    one: int = 0

    def add(self, case: Case, page: int, old: int, truth: int) -> None:
        """Count original and replacement hits, grouped by the evaluation article."""
        self.n += 1
        self.pages.add(page)
        self.origins.add(case.source_article)
        self.one += old == truth
        for name, vote in zip(EXCLUSIONS, (case.site, case.article), strict=True):
            self.details[name].update(status(case.q, vote, old))
        for method, y in case.choices(old).items():
            self.scores[method].add(page, truth, y, case.q.primary)

    def describe(self, label: str) -> None:
        """Report counts of removed placements and effects on the original choice."""
        for name in EXCLUSIONS:
            c = self.details[name]
            if (
                sum(c[k] for k in ("none", "silent", "weak", "one", "same", "rival"))
                != self.n
            ):
                raise ValueError("Unclassified vote")
            print(label, name, self.n, len(self.pages), len(self.origins), *c.values())

    def report(self, label: str) -> None:
        """Pair exact author hits with the original changes on the same cuts."""
        for method, score in self.scores.items():
            print(label, method, self.n, len(self.pages), self.one, *score.values())


def report(source: Corpus) -> None:
    """Use the original author continuation only to score the completed choices."""
    old = words(source.work / "original")
    pages = words(source.prose / source.split / "pages")
    data = (source.work / "deletions").read_bytes()
    all_cuts: dict[str, Group] = defaultdict(Group)
    first: dict[str, Group] = defaultdict(Group)
    for q, row in zip(sample(source), ROW.iter_unpack(data), strict=True):
        case = Case.parse(q, row)
        page = pages[bisect_right(source.first, q.n) - 1]
        truth = source.opening(q.n)[1]
        for group in case.groups():
            if page not in all_cuts[group].pages:
                first["first_" + group].add(case, page, old[q.n], truth)
            all_cuts[group].add(case, page, old[q.n], truth)
    print(
        "scope exclude n pages origins removed supported lower none silent weak one same lower_same rival"
    )
    for name, total in chain(all_cuts.items(), first.items()):
        total.describe(name)
    print("scope method n pages one proposal ordinary different gain loss up down")
    for name, total in chain(all_cuts.items(), first.items()):
        total.report(name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", choices=("pilot", "dev", "test"))
    parser.add_argument("action", choices=("issue", "report"))
    args = parser.parse_args()
    (issue if args.action == "issue" else report)(Corpus(args.dataset))
