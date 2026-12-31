"""Hide which of two ordinary sites with matching neighbors contained each word."""

from __future__ import annotations

import argparse
from collections import defaultdict
from hashlib import sha256
from heapq import heappush, heapreplace
from itertools import combinations, groupby, pairwise, starmap
from operator import itemgetter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.revisions.meaning.labels import repeated
from ai.training.revisions.meaning.positions import PAIRS, distinct
from ai.training.revisions.meaning.requests import numbers, paths
from ai.training.revisions.meaning.transfer import History

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.revisions.meaning.transfer import Pair, Partner


class Site(NamedTuple):
    """The first use of the lowercase source on an eligible ordinary article."""

    page: int
    row: int
    start: int
    x: int
    l2: str
    l1: str
    r1: str
    r2: str

    def code(self) -> bytes:
        """Mix uses independently of their exteriors."""
        return sha256(f"near/{self.row}/{self.start}/{self.x}".encode()).digest()

    def frame(self, ids: dict[str, int]) -> Pair:
        """Send only the two varying words, and no page or source information."""
        return ids.get(self.l2, 0), ids.get(self.r2, 0)


def ordinary(split: str) -> Iterator[tuple[int, int, str]]:
    """Hold out unchanged nonrepeated paragraphs throughout."""
    pilot = split == "pilot"
    name = "dev" if pilot else split
    excluded = repeated(name)
    with (PAIRS / (name + ".pairs.tsv")).open(encoding="utf-8") as f:
        for line in f:
            key, _, _, row, old, new = line.rstrip("\n").split("\t")
            page = int(key)
            if old == new and int(row) not in excluded and (not pilot or page % 4 == 0):
                yield page, int(row), new


class Gather:
    """Read the unchanged occurrences before considering the proposed pairing."""

    def __init__(self, heads: set[int], names: list[str]) -> None:
        """Recognize only eligible held-out spellings."""
        self.start: dict[str, set[int]] = defaultdict(set)
        self.ids = {names[i]: i for i in heads}
        for name in self.ids:
            self.start[name.split()[0]].add(len(name.split()))
        self.uses: dict[int, list[tuple[int, Site]]] = defaultdict(list)

    def positions(self, page: int, row: int, text: str) -> Iterator[Site]:
        """Read unbroken lower-case words between two actual positions per side."""
        words = text.split()
        for a in range(2, len(words) - 2):
            widths = self.start.get(words[a])
            if not widths:
                continue
            for width in sorted(widths):
                b = a + width
                x = self.ids.get(" ".join(words[a:b]))
                if x and b + 2 <= len(words):
                    yield Site(
                        page,
                        row,
                        a,
                        x,
                        words[a - 2].casefold(),
                        words[a - 1],
                        words[b],
                        words[b + 1].casefold(),
                    )

    def collect(self, split: str) -> list[Site]:
        """Keep one use per term and article, then at most 64 articles per term."""
        for page, group in groupby(ordinary(split), key=itemgetter(0)):
            seen: set[int] = set()
            for _, row, text in group:
                for site in self.positions(page, row, text):
                    if site.x in seen:
                        continue
                    seen.add(site.x)
                    self.retain(site)
        return [site for visits in self.uses.values() for _, site in visits]

    def retain(self, site: Site) -> None:
        """Sample by article and term without regard to exterior words."""
        rank = sha256(f"uses/{site.page}/{site.x}".encode()).digest()
        item = -int.from_bytes(rank), site
        visits = self.uses[site.x]
        if len(visits) < 64:
            heappush(visits, item)
        elif visits[0] < item:
            heapreplace(visits, item)


class Task(NamedTuple):
    """Two uses of different sources with corresponding preferred partners."""

    a: Site
    b: Site
    y: int
    z: int

    def code(self, purpose: str) -> bytes:
        """Choose a pairing order and a separate coin for the observed arrangement."""
        a, b = self.a, self.b
        return sha256(
            f"{purpose}/{a.row}/{a.start}/{a.x}/{b.row}/{b.start}/{b.x}".encode()
        ).digest()

    def terms(self) -> tuple[int, int, int, int]:
        """Preserve both original and substitute spellings across all trials."""
        return self.a.x, self.b.x, self.y, self.z

    def valid(self, names: list[str]) -> bool:
        """Reject one article, shared terms, shared spelling or identical outside positions."""
        a, b = self.a, self.b
        if (
            a.page == b.page
            or a.l2 == b.l2
            or a.r2 == b.r2
            or len(set(self.terms())) < 4
        ):
            return False
        terms = [names[i] for i in self.terms()]
        outside = {a.l2, b.l2, a.r2, b.r2}
        if any(outside.intersection(t.split()) for t in terms):
            return False
        return all(starmap(distinct, combinations(terms, 2)))


def proposals(
    sites: list[Site], group: dict[int, Partner], names: list[str]
) -> list[Task]:
    """Test adjacent uses in a hashed circle separately at each word width and near frame."""
    buckets: dict[tuple[int, str, str], list[Site]] = defaultdict(list)
    for s in sites:
        if s.x in group:
            buckets[(names[s.x].count(" "), s.l1, s.r1)].append(s)
    result: list[Task] = []
    for bucket in buckets.values():
        if len(bucket) < 2:
            continue
        bucket.sort(key=Site.code)
        if len(bucket) > 2:
            bucket.append(bucket[0])
        for a, b in pairwise(bucket):
            task = Task(a, b, group[a.x].y, group[b.x].y)
            if task.valid(names):
                result.append(task)
    return sorted(result, key=lambda t: t.code("draw"))


class Panel:
    """Draw disjoint articles and optionally disjoint terms in hash order."""

    def __init__(self, *, unique: bool) -> None:
        """Initialize each comparison separately."""
        self.pages: set[int] = set()
        self.terms: set[int] = set()
        self.unique = unique
        self.count = 0

    def admit(self, task: Task) -> bool:
        """Allow at most one appearance of either article in the same panel."""
        pair = task.a.page, task.b.page
        if not self.pages.isdisjoint(pair) or (
            self.unique and not self.terms.isdisjoint(task.terms())
        ):
            return False
        self.pages.update(pair)
        self.terms.update(task.terms())
        self.count += 1
        return True


def questions(split: str, held: Path, training: Path) -> None:
    """Keep labels away from the predictor and preserve all page and slot addresses."""
    names = (training / "centers").read_text(encoding="utf-8").splitlines()
    ids = numbers(training / "forms")
    evidence = History(training)
    sites = Gather(set(evidence.edit), names).collect(split)
    print("distinct site sample", len(sites))
    with (
        (held / "contexts").open("w", encoding="ascii") as q,
        (held / "contexts.key").open("w", encoding="ascii") as key,
    ):
        for role, group in evidence.partners.items():
            tasks = proposals(sites, group, names)
            panels = {
                s: Panel(unique=s.endswith("_unique"))
                for s in ("all", "all_unique", "fresh", "fresh_unique")
            }
            for t in tasks:
                a, b = t.a, t.b
                u, v = a.frame(ids), b.frame(ids)
                unseen = evidence.fresh(a.x, u, v) and evidence.fresh(b.x, u, v)
                flip = t.code("placement")[0] % 2
                if flip:
                    u, v = v, u
                for label, panel in panels.items():
                    if (unseen or not label.startswith("fresh")) and panel.admit(t):
                        print(role, a.x, b.x, *u, *v, file=q)
                        print(
                            label,
                            a.page,
                            a.row,
                            a.start,
                            b.page,
                            b.row,
                            b.start,
                            flip,
                            file=key,
                        )
            print(role, len(tasks), {k: p.count for k, p in panels.items()})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("pilot", "dev", "test"))
    split = parser.parse_args().split
    questions(split, *paths(split))
