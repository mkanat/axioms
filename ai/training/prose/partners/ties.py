"""Hold top first-position support fixed and use other observations to break ties."""

from __future__ import annotations

import argparse
from bisect import bisect_left, bisect_right
from collections import Counter
from struct import Struct
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT
from ai.training.prose.partners.records import Followers, integers, panels, rules

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.partners.records import Panel

BASES = ("pool", "product", "admitted", "admitted_twice")
RANKS = (
    "latest",
    "common",
    "across",
    "repeated",
    "twice_mirror",
    "twice_split",
    "twice_hide",
    "amount_twice",
    "first_twice",
    "follow",
    "follow_mirror",
    "reciprocal",
    "reciprocal_mirror",
    "pair_first",
    "pair_common",
)
ENCODE = Struct(f"<{6 + 2 * len(RANKS)}I")


class Contest(NamedTuple):
    """Indices of winning donors, including opposite rankings of the same ties."""

    number: int
    rule: str
    choices: int
    fewest: int
    most: int
    letters: bool
    selected: dict[str, tuple[int, int]]

    def pack(self) -> bytes:
        """Encode zero-based donor indices in the original training order."""
        return ENCODE.pack(
            self.number,
            BASES.index(self.rule),
            self.choices,
            self.fewest,
            self.most,
            self.letters,
            *(index for pair in self.selected.values() for index in pair),
        )


def read(work: Path, split: str) -> Iterator[Contest]:
    """Retrieve the choices without reconstructing their eligibility."""
    with (work / f"{split}.ties").open("rb") as source:
        while record := source.read(ENCODE.size):
            fields = ENCODE.unpack(record)
            pairs = {
                k: (fields[6 + 2 * i], fields[7 + 2 * i]) for i, k in enumerate(RANKS)
            }
            yield Contest(
                fields[0],
                BASES[int(fields[1])],
                fields[2],
                fields[3],
                fields[4],
                bool(fields[5]),
                pairs,
            )


def finish(p: Panel, sites: list[int]) -> int:
    """Among sites agreeing at +1, let each later column choose in turn."""
    for k in range(1, 6):
        if len(sites) == 1:
            break
        votes = Counter(p.donors[i].words[k] for i in sites)
        pick = max(votes, key=votes.__getitem__)
        sites = [i for i in sites if p.donors[i].words[k] == pick]
        if not pick:
            break
    return sites[0]


class Ties:
    """Resolve among maximizers of the original first-position ballot only."""

    def __init__(self, base: Path) -> None:
        """Use only training evidence and finished votes."""
        work = base / "prose" / "partners"
        self.bits = {k: 1 << bit for bit, k in enumerate(rules(work))}
        self.follows = Followers(work)
        self.totals = integers(base / "links" / "index" / "counts")
        self.letters = (base / "prose" / "train" / "letters").read_bytes()

    def tied(self, p: Panel, rule: str) -> dict[int, list[int]]:
        """Recover first-position ties by count or by pairs of agreeing sites."""
        groups: dict[int, list[int]] = {}
        for i, mask in enumerate(p.members):
            if mask & self.bits[rule]:
                groups.setdefault(p.donors[i].words[0], []).append(i)
        values = {word: len(sites) for word, sites in groups.items()}
        if rule == "product":
            start, stop = self.follows.starts[p.x : p.x + 2]
            words = self.follows.words
            for w in values:
                values[w] *= bisect_right(words, w, start, stop) - bisect_left(
                    words, w, start, stop
                )
        maximum = max(values.values())
        return {w: sites for w, sites in groups.items() if values[w] == maximum}

    def resolve(self, p: Panel, rule: str) -> Contest:
        """Choose the greatest and smallest support within one fixed set."""
        groups = self.tied(p, rule)
        choices = {w: finish(p, sites) for w, sites in groups.items()}
        if len(groups) < 2 or next(iter(choices.values())) + 1 != p.votes[rule].column:
            raise ValueError("Unexpected order or missing first-column tie")
        ranks: dict[str, tuple[int, int]] = {}
        for name in RANKS:
            if name == "latest":
                scores = {w: sites[-1] for w, sites in groups.items()}
            elif name == "common":
                scores = {w: self.totals[w + 1] - self.totals[w] for w in groups}
            else:
                bit = self.bits[name]
                scores = {
                    w: sum(bool(p.members[i] & bit) for i in sites)
                    for w, sites in groups.items()
                }
            hi = max(scores, key=scores.__getitem__)
            lo = min(scores, key=scores.__getitem__)
            ranks[name] = choices[hi], choices[lo]
        sizes = [len(sites) for sites in groups.values()]
        return Contest(
            p.number,
            rule,
            len(groups),
            min(sizes),
            max(sizes),
            all(self.letters[w] for w in groups),
            ranks,
        )


def run(base: Path, split: str) -> None:
    """Store all competing decisions when the last pair is unseen."""
    work = base / "prose" / "partners"
    ties = Ties(base)
    counts: Counter[str] = Counter()
    with (work / f"{split}.ties").open("wb") as stream:
        for p in panels(work, split):
            if p.one.width != 1:
                continue
            for rule in BASES:
                if p.votes[rule].flags & 4:
                    stream.write(ties.resolve(p, rule).pack())
                    counts[rule] += 1
    print(dict(counts))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    run(ROOT / "prose" / "pilot" if args.pilot else ROOT, args.split)
