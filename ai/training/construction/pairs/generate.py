"""Construct a new adjacency from the Mobility of two unordered words."""

from __future__ import annotations

import argparse
from collections import defaultdict
from itertools import pairwise, product
from typing import TYPE_CHECKING, NamedTuple

from ai.training.construction.engine import Evidence, clean, improves
from ai.training.construction.interval import Intervals
from ai.training.construction.pairs.panel import WORK
from ai.training.corpus.prepare import number

if TYPE_CHECKING:
    from collections.abc import Iterator
    from typing import TextIO

    from ai.training.construction.engine import Row, Score
    from ai.training.construction.pairs.panel import Pair


class Proposal(NamedTuple):
    """A proposed row and the source rows supporting it."""

    words: Row
    stop: str
    origin: str
    sources: Row

    @property
    def text(self) -> str:
        """Render without inferring case."""
        return " ".join(self.words) + self.stop


def _sides(
    evidence: Evidence, x: str, y: str, *, left: bool
) -> Iterator[tuple[Row, str, str, str]]:
    """Yield the retained part, its first discarded neighbor, stop and source."""
    for source, row in evidence.donors[x]:
        if y in row:
            continue
        for i in range(1, len(row) - 2):
            if row[i] == x:
                part = row[: i + 1] if left else row[i:-1]
                neighbor = row[i + 1 if left else i - 1]
                if len(part) <= 13 and neighbor != x:
                    yield part, neighbor, row[-1], source


class Rearrange:
    """Require observed signed positions around a single unobserved link."""

    def __init__(self, evidence: Evidence):
        """Index possible intervening links by their two Masses."""
        self.evidence = evidence
        self.rows: dict[Pair, list[Row]] = defaultdict(list)
        for row in evidence.sources:
            for a, b in pairwise(row):
                if a != b and a.isalpha() and b.isalpha():
                    self.rows[(a, b)].append(row)

    def neighbors(self, x: str, y: str, distance: int) -> dict[str, str]:
        """Find a witness for each relative position without using a shared row."""
        witnesses: dict[str, str] = {}
        for row, i in self.evidence.positions[x]:
            if y in row or not 0 <= i + distance < len(row):
                continue
            word = row[i + distance]
            if word != x and word.isalpha():
                witnesses.setdefault(word, self.evidence.sources[row])
        return witnesses

    def _middles(
        self, x: str, y: str, links: dict[Pair, str]
    ) -> Iterator[tuple[Proposal, str, str]]:
        """Replace q p by x y in any supporting row with observed flanks."""
        left = self.neighbors(x, y, -1)
        right = self.neighbors(y, x, 1)
        after = self.neighbors(x, y, 1)
        before = self.neighbors(y, x, -1)
        for pair in links:
            q, p = pair
            for row in self.rows[pair]:
                if not 6 <= len(row) <= 16 or x in row or y in row or not clean(row):
                    continue
                for i in range(1, len(row) - 3):
                    if (
                        row[i : i + 2] == (q, p)
                        and row[i - 1] in left
                        and row[i + 2] in right
                    ):
                        sources = (after[p], self.evidence.sources[row], before[q])
                        words = (*row[:i], x, y, *row[i + 2 : -1])
                        yield Proposal(words, row[-1], f"{q} {p}", sources), q, p

    def designs(
        self, x: str, y: str, links: dict[Pair, str]
    ) -> Iterator[tuple[Row, Proposal, str, str]]:
        """Combine x p and q y. Optionally require q p, or use its entire row."""
        left = _sides(self.evidence, x, y, left=True)
        right = _sides(self.evidence, y, x, left=False)
        for (a, p, stop, first), (b, q, mark, last) in product(left, right):
            if p == q or stop != mark or not 5 <= len(a) + len(b) <= 15:
                continue
            proof = links.get((q, p), "-")
            rules = ("loose", "linked") if proof != "-" else ("loose",)
            proposal = Proposal(a + b, stop, f"{q} {p}", (first, proof, last))
            yield rules, proposal, q, p
        for proposal, q, p in self._middles(x, y, links):
            yield ("middle",), proposal, q, p

    def connections(self, x: str, y: str) -> tuple[int, dict[Pair, str]]:
        """Count possible links and retain one supporting row per witnessed link."""
        after = self.neighbors(x, y, 1)
        before = self.neighbors(y, x, -1)
        possible = len(after) * len(before) - len(after.keys() & before.keys())
        links: dict[Pair, str] = {}
        for q, p in product(before, after):
            for row in self.rows.get((q, p), []):
                if x not in row and y not in row:
                    links[(q, p)] = self.evidence.sources[row]
                    break
        return possible, links

    def choices(
        self, a: str, b: str, ties: set[str]
    ) -> tuple[dict[str, Proposal], dict[str, tuple[int, int]]]:
        """Try both orders. Compare the weaker positional agreement first."""
        best: dict[str, Score] = {}
        picks: dict[str, Proposal] = {}
        counts: dict[str, tuple[int, int]] = {}
        for x, y in ((a, b), (b, a)):
            possible, links = self.connections(x, y)
            counts[x] = possible, len(links)
            for rules, pick, q, p in self.designs(x, y, links):
                if len(set(pick.words)) != len(pick.words):
                    continue
                low, high = sorted(
                    (self.evidence.compare(x, q), self.evidence.compare(y, p))
                )
                for name in rules:
                    if (
                        (name not in best or (low, high) >= best[name][:2])
                        and self.evidence.fresh(pick.words)
                        and improves(best, name, (low, high, number(pick.text)), ties)
                    ):
                        picks[name] = pick
        return picks, counts


def record(
    stream: TextIO,
    evidence: Evidence,
    request: str,
    picks: dict[str, Proposal],
    ties: set[str],
) -> None:
    """Record the selected sentence, provenance and maximum training overlap."""
    for name, pick in sorted(picks.items()):
        print(
            request,
            name,
            pick.text,
            len(pick.words),
            evidence.longest(pick.words),
            int(name in ties),
            pick.origin,
            *pick.sources,
            sep="\t",
            file=stream,
        )


def generate() -> None:
    """Read training data and unordered requests only. Keep the source IDs."""
    evidence = Evidence()
    old = Intervals(evidence)
    new = Rearrange(evidence)
    with (
        (WORK / "outputs.tsv").open("w") as stream,
        (WORK / "orders.tsv").open("w") as order,
    ):
        for request in (WORK / "requests.txt").read_text().splitlines():
            a, b = request.split()
            ties: set[str] = set()
            picks, counts = new.choices(a, b, ties)
            print(request, *counts[a], *counts[b], sep="\t", file=order)
            if join := evidence.choices((a, b), ties).get("mass"):
                sources = (join.first.source, join.last.source)
                picks["mass"] = Proposal(join.words, join.stop, join.pivot, sources)
            if transfer := old.choices((a, b), ties).get("inside"):
                frame = transfer.frame
                origin = f"{frame.row[frame.i]} {frame.row[frame.j]}"
                sources = (
                    evidence.sources[frame.row],
                    evidence.sources[transfer.donor.row],
                )
                picks["inside"] = Proposal(
                    transfer.words, frame.row[-1], origin, sources
                )
            record(stream, evidence, request, picks, ties)


def explain(a: str, b: str) -> None:
    """Show how each chosen sentence follows from the supporting links."""
    evidence = Evidence()
    picks, counts = Rearrange(evidence).choices(a, b, set())
    for first, second in ((a, b), (b, a)):
        possible, linked = counts[first]
        print(first, second, linked, "of", possible, "links")
    if not picks:
        print("No eligible construction.")
    for name, pick in picks.items():
        x, y = sorted((a, b), key=pick.words.index)
        q, p = pick.origin.split()
        print(name, pick.text)
        for pair, source in zip(((x, p), (q, p), (q, y)), pick.sources, strict=True):
            if source != "-":
                print(source, *pair)
        for word, other in ((x, q), (y, p)):
            print(word, other, f"{evidence.compare(word, other):.4f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("words", nargs="*")
    args = parser.parse_args()
    terms = tuple(word.casefold() for word in args.words)
    if not terms:
        generate()
    elif len(set(terms)) == len(terms) == 2 and all(word.isalpha() for word in terms):
        explain(terms[0], terms[1])
    else:
        parser.error("Supply two distinct alphabetic words, or none for the survey.")
