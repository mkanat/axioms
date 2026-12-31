"""Check proposed spelling correspondences on independently held-out books."""

from __future__ import annotations

from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.editions.overlap import letters
from ai.training.editions.discover.bridges import read
from ai.training.editions.unpaired.cohort import OUT, PILOT, joined, selection
from ai.training.editions.unpaired.recovery import table

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.editions.discover.bridges import Pairs

type Uses = dict[str, set[int]]


class Support(NamedTuple):
    """Assess recurrence of a link, counting each address at most once per link."""

    proposed: int
    seen: int
    exclusive: int
    links: int
    observations: int
    rows: int


class Texts(NamedTuple):
    """Index spellings and spellings present on just one side of their address."""

    left: Uses
    right: Uses
    only_left: Uses
    only_right: Uses

    @classmethod
    def collect(cls, pair: str, split: str) -> Texts:
        """Look at the address keys only here, after every forecast."""
        a, b = pair.split("-")
        result = cls(*(defaultdict[(str, set[int])](set) for _ in range(4)))
        for row in joined(pair, split):
            x, y = (set(letters(row.text[e])) for e in (a, b))
            for mapping, words in zip(result, (x, y, x - y, y - x), strict=True):
                for w in words:
                    mapping[w].add(row.row)
        return result

    def score(self, proposals: Pairs) -> Support:
        """Require different words in corresponding held-out passages."""
        available = supported = hits = observations = 0
        covered: set[int] = set()
        for x, y in proposals:
            if x not in self.left or y not in self.right:
                continue
            available += 1
            if x not in self.only_left or y not in self.only_right:
                continue
            supported += 1
            common = self.only_left[x] & self.only_right[y]
            hits += bool(common)
            observations += len(common)
            covered.update(common)
        return Support(
            len(proposals), available, supported, hits, observations, len(covered)
        )

    def absent(self, proposals: Pairs) -> Pairs:
        """Require no known corresponding training passage containing both words."""
        return {(x, y) for x, y in proposals if self.left[x].isdisjoint(self.right[y])}


def inventories(root: Path) -> dict[str, Pairs]:
    """Compare first links with further additions and alternative rules."""
    names = (
        "edge",
        "topic",
        "opposite",
        "rotate",
        "different",
        "letters",
        "again",
        "divide",
        "unused",
    )
    links = {name: read(root / f"{name}.words") for name in names}
    for name in ("again", "divide", "unused"):
        links["new_" + name] = links[name] - links["edge"]
    return links


def results(pairs: tuple[str, ...], out: Path = OUT) -> None:
    """Use the pilot texts or the fresh common address subset in both splits."""
    stage, part = ("pilot", "dev") if pairs == PILOT else ("test", "test")
    records: list[tuple[object, ...]] = []
    for pair in pairs:
        prior, new = Texts.collect(pair, "train"), Texts.collect(pair, part)
        for name, links in inventories(out / pair / "align").items():
            for group, offers in (("all", links), ("absent", prior.absent(links))):
                records.append((pair, name, group, *new.score(offers)))
    table(
        out / f"{stage}.transfer.tsv",
        ("pair", "rule", "training", *Support._fields),
        records,
    )


if __name__ == "__main__":
    results(selection(__doc__))
