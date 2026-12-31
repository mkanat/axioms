"""Try a two-word Collection in the position of a single Mass."""

from __future__ import annotations

import argparse
from collections import defaultdict
from itertools import product
from typing import TYPE_CHECKING

from ai.training.construction.engine import Evidence, clean, improves
from ai.training.construction.pairs.generate import Proposal, Rearrange, record
from ai.training.construction.pairs.panel import WORK
from ai.training.corpus.prepare import number

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.construction.engine import Row, Score
    from ai.training.construction.pairs.panel import Pair


class Side:
    """Positions and contiguous runs looking outward from one end."""

    def __init__(self, evidence: Evidence, word: str, *, left: bool):
        """Record observed positions and all stretches up to the output limit."""
        self.runs: set[Row] = set()
        self.columns: set[tuple[str, int]] = set()
        for row, i in evidence.positions[word]:
            ray = (*reversed(row[:i]), "<Start>") if left else row[i + 1 :]
            for d, symbol in enumerate(ray[:15], 1):
                self.columns.add((symbol, d))
                self.runs.add(ray[:d])

    def coverage(self, ray: Row) -> float:
        """Check the position of each word independently."""
        return sum((w, d) in self.columns for d, w in enumerate(ray, 1)) / len(ray)

    def observed(self, ray: Row) -> float:
        """Check how much of the side was observed together."""
        for j in range(1, len(ray) + 1):
            if ray[:j] not in self.runs:
                return (j - 1) / len(ray)
        return 1.0


class Collections:
    """Find rows whose immediate context can admit the proposed unit."""

    def __init__(self, evidence: Evidence):
        """Index complete frames by immediate neighbors of the displaced word."""
        self.evidence = evidence
        self.movement = Rearrange(evidence)
        self.frames: dict[Pair, list[tuple[Row, int]]] = defaultdict(list)
        for row in evidence.sources:
            if 5 <= len(row) <= 15 and clean(row):
                for i in range(1, len(row) - 2):
                    self.frames[(row[i - 1], row[i + 1])].append((row, i))

    def _frames(self, x: str, y: str) -> Iterator[tuple[Row, int, Proposal]]:
        before = self.movement.neighbors(x, y, -1)
        after = self.movement.neighbors(y, x, 1)
        for prev, nxt in product(before, after):
            for row, i in self.frames.get((prev, nxt), []):
                n = len(row)
                if x in row or y in row or 4 * max(i, n - i - 2) > 3 * n:
                    continue
                words = (*row[:i], x, y, *row[i + 1 : -1])
                if n != len(set(words)):
                    continue
                sources = (before[prev], self.evidence.sources[row], after[nxt])
                yield row, i, Proposal(words, row[-1], row[i], sources)

    def _ranks(
        self, x: str, y: str, possible: int
    ) -> Iterator[tuple[Proposal, str, Score]]:
        left, right = (
            Side(self.evidence, x, left=True),
            Side(self.evidence, y, left=False),
        )
        profile = {
            (w, d)
            for word, sign in ((x, 1), (y, -1))
            for w, d in self.evidence.profiles[word]
            if d == sign
        }
        for row, i, pick in self._frames(x, y):
            target = self.evidence.profiles[row[i]]
            overlap = 2 * len(target & profile) / (len(target) + len(profile))
            head = (*reversed(row[:i]), "<Start>")
            tail = row[i + 1 :]
            columns = sorted((left.coverage(head), right.coverage(tail)))
            runs = sorted((left.observed(head), right.observed(tail)))
            tie = number(pick.text)
            for name, score in (
                ("hash", (possible, tie)),
                ("unit", (possible, overlap, tie)),
                ("columns", (possible, *columns, overlap, tie)),
                ("runs", (possible, *runs, overlap, tie)),
            ):
                yield pick, name, score

    def choices(self, a: str, b: str, ties: set[str]) -> dict[str, Proposal]:
        """Use the same possible orderings for all frame comparisons."""
        picks: dict[str, Proposal] = {}
        best: dict[str, Score] = {}
        direct, counts = self.movement.choices(a, b, ties)
        if "loose" in direct:
            picks["loose"] = direct["loose"]
        for x, y in ((a, b), (b, a)):
            possible = counts[x][0]
            for pick, name, score in self._ranks(x, y, possible):
                if name in best and score[:-1] < best[name][:-1]:
                    continue
                if self.evidence.fresh(pick.words) and improves(
                    best, name, score, ties
                ):
                    picks[name] = pick
        return picks

    def matched(self, a: str, b: str, ties: set[str]) -> dict[str, Proposal]:
        """Hold the order and length fixed, optionally the position and terminator."""
        choices = self.choices(a, b, ties)
        if "hash" not in choices:
            return {}
        picks = {"hash": choices["hash"]}
        best: dict[str, Score] = {}
        for name in ("columns", "runs"):
            reference = picks[name] = choices[name]
            x, y = sorted((a, b), key=reference.words.index)
            for _, i, pick in self._frames(x, y):
                if len(pick.words) != len(reference.words) or not self.evidence.fresh(
                    pick.words
                ):
                    continue
                score = (number(pick.text),)
                size = "length_" + name
                slot = "place_" + name
                if improves(best, size, score, ties):
                    picks[size] = pick
                if (
                    i == reference.words.index(x)
                    and pick.stop == reference.stop
                    and improves(best, slot, score, ties)
                ):
                    picks[slot] = pick
        return picks


def generate(terms: list[str], *, matched: bool) -> None:
    """Construct an individual example or the fixed panel of requests."""
    evidence = Evidence()
    units = Collections(evidence)
    choose = units.matched if matched else units.choices
    prefix = "length" if matched else "unit"
    if terms:
        picks = choose(terms[0], terms[1], set())
        if not picks:
            print("No eligible construction.")
        for name, pick in picks.items():
            print(name, pick.text, *pick.sources)
            if name == "loose":
                print("Discarded nearest words", pick.origin)
                continue
            x, y = sorted(terms, key=pick.words.index)
            i = pick.words.index(x)
            head = (*reversed(pick.words[:i]), "<Start>")
            tail = (*pick.words[i + 2 :], pick.stop)
            print("Replaced", pick.origin, "with", x, y)
            for word, ray, left in ((x, head, True), (y, tail, False)):
                side = Side(evidence, word, left=left)
                print(
                    word,
                    "outwards",
                    *ray,
                    "columns",
                    side.coverage(ray),
                    "run",
                    side.observed(ray),
                )
        return
    with (WORK / f"{prefix}_outputs.tsv").open("w") as out:
        for request in (WORK / f"{prefix}_requests.txt").read_text().splitlines():
            a, b = request.split()
            ties: set[str] = set()
            picks = choose(a, b, ties)
            record(out, evidence, request, picks, ties)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("words", nargs="*")
    parser.add_argument("--length", action="store_true")
    args = parser.parse_args()
    terms = [w.casefold() for w in args.words]
    if terms and not (
        len(terms) == len(set(terms)) == 2 and all(w.isalpha() for w in terms)
    ):
        parser.error("Supply two distinct alphabetic words, or none for the survey.")
    generate(terms, matched=args.length)
