"""Try one change in an English utterance before looking at any links."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from itertools import accumulate, pairwise
from typing import TYPE_CHECKING, NamedTuple

from ai.training.rephrase.exchanges import WIDTH
from ai.training.rephrase.run import different, preserved
from ai.training.unspaced_rewrite.learn import CUTS, PARTS, Source, digest, read

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.rephrase.exchanges import Exchange, Words

RULES = (
    "rate",
    "count",
    "case",
    "mutual",
    "other",
    "anchor",
    "before",
    "after",
    "anywhere",
    "left",
    "right",
    "edges",
)
type Rank = tuple[float, int]


class Change(NamedTuple):
    """Location measured in letters, with cuts within the new interval."""

    start: int
    stop: int
    new: Words

    def write(self) -> str:
        """Save one proposal without information about a reference."""
        return f"{self.start},{self.stop},{' '.join(self.new)}"

    def apply(self, old: Words) -> Words:
        """Move later cuts by the change in width. Preserve all exterior cuts."""
        letters = "".join(old)
        if not (0 <= self.start < self.stop <= len(letters)) or not self.new:
            raise ValueError("Invalid interval")
        text = letters[: self.start] + "".join(self.new) + letters[self.stop :]
        delta = len(text) - len(letters)
        bounds = list(accumulate(map(len, old), initial=0))
        result = [x for x in bounds if x <= self.start]
        result.extend(self.start + x for x in accumulate(map(len, self.new[:-1])))
        result.extend(x + delta for x in bounds if x >= self.stop)
        return tuple(text[a:b] for a, b in pairwise(result))


def parse(field: str) -> Change:
    """Read the actual choice made during construction."""
    i, j, new = field.split(",")
    return Change(int(i), int(j), tuple(new.split()))


class Offer(NamedTuple):
    """A training pair and its rank before choosing a source utterance."""

    new: Words
    rank: Rank


def retain(offers: dict[str, Offer], method: str, option: Offer) -> None:
    """Break residual ties in favor of the first candidate visited."""
    if method not in offers or option.rank > offers[method].rank:
        offers[method] = option


class Inventory:
    """Find changes of one through three whole units, and compare partial cuts."""

    def __init__(self, evidence: Iterable[tuple[Exchange, bool]]) -> None:
        """Rank the same exchanges by number and proportion of positions."""
        self.whole: dict[Words, dict[str, Offer]] = defaultdict(dict)
        self.flat: dict[str, Offer] = {}
        self.prefixes: set[str] = set()
        for pair, capital in evidence:
            for p in (pair, pair.flip()):
                value = p.frames / (p.first + p.second - p.frames)
                best = Offer(p.y, (value, p.frames))
                bucket = self.whole[p.x]
                retain(bucket, "anchor", best)
                if p.x[-1] != p.y[-1]:
                    retain(bucket, "before", best)
                if p.x[0] != p.y[0]:
                    retain(bucket, "after", best)
                if p.x[0] == p.y[0] or p.x[-1] == p.y[-1]:
                    continue
                retain(bucket, "rate", best)
                retain(bucket, "count", Offer(p.y, (p.frames, 0)))
                if not capital or preserved(p.x, p.y):
                    retain(bucket, "case", best)
                if not capital and different(p.x, p.y):
                    retain(bucket, "other", best)
                key = "".join(p.x)
                if key not in self.flat or best.rank > self.flat[key].rank:
                    self.flat[key] = best
                    self.prefixes.update(key[:i] for i in range(1, len(key)))
        for x, methods in self.whole.items():
            change = methods.get("rate")
            if change and self.whole[change.new]["rate"].new == x:
                methods["mutual"] = change

    def matching(self, text: str) -> Iterator[tuple[int, int, Offer]]:
        """Apply the learned letter changes at any possible starting position."""
        for i in range(len(text)):
            for j in range(i + 1, len(text) + 1):
                part = text[i:j]
                if part in self.flat:
                    yield i, j, self.flat[part]
                if part not in self.prefixes:
                    break

    def choose(self, row: Words) -> dict[str, Change]:
        """Complete one edit, considering every permitted position."""
        scores: dict[str, Rank] = {}
        best: dict[str, Change] = {}
        marks = list(accumulate(map(len, row), initial=0))
        edges = set(marks)
        for i in range(len(row)):
            for j in range(i + 1, min(i + WIDTH, len(row)) + 1):
                for name, offer in self.whole.get(row[i:j], {}).items():
                    if name not in scores or offer.rank > scores[name]:
                        best[name] = Change(marks[i], marks[j], offer.new)
                        scores[name] = offer.rank
        for a, b, offer in self.matching("".join(row)):
            for method, permitted in (
                ("anywhere", True),
                ("left", a in edges),
                ("right", b in edges),
                ("edges", a in edges and b in edges),
            ):
                if permitted and (method not in scores or offer.rank > scores[method]):
                    best[method] = Change(a, b, offer.new)
                    scores[method] = offer.rank
        return best


def run(source: Source, panel: str) -> None:
    """Process every line identically. Do not load labels, owners or group IDs."""
    inventory = Inventory(read(source))
    path = source.folder() / f"{panel}.tsv"
    partial = path.with_suffix(".part")
    totals: Counter[str] = Counter()
    with partial.open("w", encoding="ascii") as stream:
        print(*RULES, sep="\t", file=stream)
        for row in source.rows(panel):
            changes = inventory.choose(row)
            totals.update(changes.keys())
            print(
                *(changes[r].write() if r in changes else "-" for r in RULES),
                sep="\t",
                file=stream,
            )
    partial.replace(path)
    print(path, digest(path), dict(totals), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("panel", choices=["dev", "test"])
    parser.add_argument("cuts", choices=CUTS, nargs="+")
    parser.add_argument("--part", choices=PARTS, default="full")
    args = parser.parse_args()
    for method in args.cuts:
        run(Source(method, args.part), args.panel)
