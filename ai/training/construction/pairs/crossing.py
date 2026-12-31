"""Ask how far evidence extends across a newly proposed adjacency."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ai.training.construction.engine import Evidence, improves
from ai.training.construction.pairs.generate import Rearrange, record
from ai.training.construction.pairs.panel import WORK
from ai.training.corpus.prepare import number

if TYPE_CHECKING:
    from ai.training.construction.engine import Profile, Row, Score
    from ai.training.construction.pairs.generate import Proposal


def positions(evidence: Evidence, x: str) -> Profile:
    """All signed positions for x including relative to Start."""
    return {
        (word, i - j)
        for row, i in evidence.positions[x]
        for j, word in enumerate(("<Start>", *row), -1)
    }


def coverage(profile: Profile, side: Row, sign: int) -> float:
    """Start at two since the other requested word is one step away."""
    return sum((word, sign * d) in profile for d, word in enumerate(side, 2)) / len(
        side
    )


def same(a: Row, b: Row) -> int:
    """Count the unbroken run from the junction outwards."""
    for i, (x, y) in enumerate(zip(a, b, strict=False)):
        if x != y:
            return i
    return min(len(a), len(b))


class Across:
    """Read both original rows from either end of the new link."""

    def __init__(self, evidence: Evidence):
        """Recover full donors, including duplicate rows with different IDs."""
        self.evidence = evidence
        self.exchange = Rearrange(evidence)
        self.rows = {
            source: row
            for options in evidence.donors.values()
            for source, row in options
        }

    def evidence_at_join(
        self, pick: Proposal, x: str, px: Profile, py: Profile
    ) -> tuple[Score, Score]:
        """Compare the retained portions to the requested Masses and discarded portions."""
        a = self.rows[pick.sources[0]]
        b = self.rows[pick.sources[-1]]
        i = pick.words.index(x)
        j = len(b) - len(pick.words) + i
        left = (*reversed(a[:i]), "<Start>")
        right = b[j + 1 :]
        signed = sorted((coverage(py, left, 1), coverage(px, right, -1)))
        matched = sorted(
            (same(left, (*reversed(b[: j - 1]), "<Start>")), same(right, a[i + 2 :]))
        )
        return tuple(signed), tuple(matched)

    def choose(
        self, a: str, b: str, *, construct: bool
    ) -> tuple[dict[str, Proposal], set[str], list[int]]:
        """Use the same candidate pool, then vary the required agreement."""
        best: dict[str, Score] = {}
        picks: dict[str, Proposal] = {}
        ties: set[str] = set()
        counts: list[int] = []
        for x, y in ((a, b), (b, a)):
            possible, links = self.exchange.connections(x, y)
            counts.extend((possible, len(links)))
            if not construct:
                continue
            px, py = positions(self.evidence, x), positions(self.evidence, y)
            for rules, pick, q, p in self.exchange.designs(x, y, links):
                n = len(pick.words)
                if "loose" not in rules or n != len(set(pick.words)):
                    continue
                split = pick.words.index(x) + 1
                if 4 * max(split, n - split) > 3 * n:
                    continue
                signed, matched = self.evidence_at_join(pick, x, px, py)
                overlap = sorted(
                    (self.evidence.compare(x, q), self.evidence.compare(y, p))
                )
                base = (*overlap, number(pick.text))
                for name, score in (
                    ("loose", base),
                    ("direction", (possible, *base)),
                    ("matrix", (possible, *signed, *base)),
                    ("alignment", (possible, *matched, *base)),
                ):
                    if (
                        (name not in best or score[:-1] >= best[name][:-1])
                        and self.evidence.fresh(pick.words)
                        and improves(best, name, score, ties)
                    ):
                        picks[name] = pick
        return picks, ties, counts


def generate() -> None:
    """Keep the wider orientation test separate from the 80-sentence survey."""
    evidence = Evidence()
    trial = Across(evidence)
    selected = set((WORK / "follow_requests.txt").read_text().splitlines())
    with (
        (WORK / "follow_outputs.tsv").open("w") as out,
        (WORK / "follow_orders.tsv").open("w") as order,
    ):
        for request in (WORK / "follow_all.txt").read_text().splitlines():
            a, b = request.split()
            choices, ties, counts = trial.choose(a, b, construct=request in selected)
            print(request, *counts, sep="\t", file=order)
            record(out, evidence, request, choices, ties)


if __name__ == "__main__":
    generate()
