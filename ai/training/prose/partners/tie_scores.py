"""Measure tie decisions against the same earliest and alternative choices."""

from __future__ import annotations

import argparse
from collections import defaultdict
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.prose.partners.evaluate import write_table
from ai.training.prose.partners.outcomes import Paired, References
from ai.training.prose.partners.records import integers, panels
from ai.training.prose.partners.ties import BASES, read

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.partners.outcomes import Case
    from ai.training.prose.partners.records import Panel
    from ai.training.prose.partners.ties import Contest

# Compare rules on the same candidates. A control which cannot discriminate
# keeps the earliest original candidate.
SOURCE = "twice_split twice_mirror twice_hide first_twice amount_twice"
CONTROLS = {
    "pool": {"repeated": SOURCE},
    "product": {"repeated": SOURCE},
    "admitted": {
        "repeated": SOURCE,
        "follow": "follow_mirror",
        "reciprocal": "reciprocal_mirror follow repeated",
    },
    "admitted_twice": {"reciprocal": "reciprocal_mirror pair_first pair_common"},
}


def scopes(t: Case, contest: Contest, *, close: bool) -> Iterator[str]:
    """Name controls for exposure, article overlap and chooser opportunity."""
    yield "different"
    if t.clear:
        yield "clear"
    if contest.most == contest.fewest:
        yield "equal"
    if contest.most == 1:
        yield "single"
    if contest.letters:
        yield "alphabetic_choices"
    if contest.most == contest.fewest and close:
        yield "equal_close_letters"


class TieScores:
    """Report all ties and separately those with actual support differences."""

    def __init__(self, base: Path) -> None:
        """Open training totals for a matched-exposure diagnostic."""
        self.totals = integers(base / "links" / "index" / "counts")
        self.alphabetic = (base / "prose" / "train" / "letters").read_bytes()
        self.rows: dict[tuple[int | str, ...], Paired] = defaultdict(Paired)

    def close(self, a: int, b: int) -> bool:
        """Check whether these alphabetic choices differ at most twofold in uses."""
        x = self.totals[a + 1] - self.totals[a]
        y = self.totals[b + 1] - self.totals[b]
        return bool(
            self.alphabetic[a] and self.alphabetic[b] and max(x, y) <= 2 * min(x, y)
        )

    def add(self, p: Panel, t: Case, vote: Contest) -> None:
        """Compare the high and low extremes chosen without consulting the target."""
        baseline = p.choice(vote.rule)
        for rank, controls in CONTROLS[vote.rule].items():
            best, worst = vote.selected[rank]
            hi = p.donors[best].words
            lo = p.donors[worst].words
            compare = {"earliest": baseline, "weakest": lo}
            for name in ("latest", "common", *controls.split()):
                compare[name] = p.donors[vote.selected[name][0]].words
            for name, old in compare.items():
                self.rows[(vote.rule, rank, name, "all")].add(t, old, hi)
                if hi[0] == lo[0]:
                    continue
                for scope in scopes(t, vote, close=self.close(hi[0], old[0])):
                    self.rows[(vote.rule, rank, name, scope)].add(t, old, hi)


def run(base: Path, split: str) -> None:
    """Join the stored tie decisions to held-out references in source order."""
    work = base / "prose" / "partners"
    votes = read(work, split)
    refs = References(base, split)
    results = TieScores(base)
    for p in panels(work, split):
        if p.one.width != 1:
            continue
        for rule in BASES:
            if p.votes[rule].flags & 4:
                vote = next(votes)
                if vote.number != p.number or vote.rule != rule:
                    raise ValueError("Unmatched first-position tie")
                results.add(p, refs.recover(p), vote)
    if next(votes, None):
        raise ValueError("Extra first-position decisions")
    write_table(work / f"{split}.ties.tsv", "base rank control scope", results.rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    run(ROOT / "prose" / "pilot" if args.pilot else ROOT, args.split)
