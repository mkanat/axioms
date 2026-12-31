"""Compare actual and exchanged positional evidence after both arms have answered."""

from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT
from ai.training.prose.partners.agreement import enough, source
from ai.training.prose.partners.evaluate import write_table
from ai.training.prose.partners.matched import RULES, TRIALS, read
from ai.training.prose.partners.outcomes import Paired, References
from ai.training.prose.partners.records import panels

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.literal.audit import Words
    from ai.training.prose.partners.matched import Decision, Pair
    from ai.training.prose.partners.outcomes import Case
    from ai.training.prose.partners.records import Panel


class Replies(NamedTuple):
    """Both arms, their common fallback, and the amount of active evidence."""

    rule: str
    actual: Words
    control: Words
    base: Words
    size: int
    alternative: int


def agreement(p: Panel, draws: Pair) -> Replies:
    """Replace only the evidence for the second stage of the selected writer."""
    direct = p.choice("one")
    allowed = not enough(p.votes["any"])
    base = p.choice(source(p, ("any", "known")))
    if base[0] == direct[0]:
        base = direct

    def reply(decision: Decision) -> tuple[Words, int]:
        if not allowed or not decision.majority:
            return base, 0
        w = p.donors[decision.winner - 1].words
        return (w if w[0] != direct[0] else direct), decision.size

    proposal, yes = reply(draws.actual[0])
    other, no = reply(draws.alternative[0])
    return Replies("agreement", proposal, other, base, yes, no)


def ballots(p: Panel, info: Pair) -> Iterator[Replies]:
    """Match all original choices and the controls with new proposals required."""
    yield agreement(p, info)
    if not p.votes["pool"].size:
        return
    for j, (a, b) in enumerate(zip(info.actual, info.alternative, strict=True)):
        if j < len(RULES):
            rule = RULES[j]
            w = p.votes[rule]
            if a != (w.size, w.column, int(enough(w))):
                raise ValueError(f"Recount differs at {p.number}")
            fallback = p.choice("pool")
        elif info.fresh.size:
            rule = f"new_{RULES[j - len(RULES)]}"
            fallback = p.donors[info.fresh.winner - 1].words
        else:
            continue
        actual = p.donors[a.winner - 1].words if a.size else fallback
        control = p.donors[b.winner - 1].words if b.size else fallback
        yield Replies(rule, actual, control, fallback, a.size, b.size)


@dataclass(slots=True)
class Sample:
    """Count the alternative spellings available on each successive draw."""

    n: int = 0
    matched: int = 0
    pool: int = 0
    fresh: int = 0
    origins: set[int] = field(default_factory=set)
    others: set[int] = field(default_factory=set)

    def add(self, p: Panel, info: Pair) -> None:
        """Include unsuccessful searches in the overall denominator."""
        self.n += 1
        if info.other:
            self.matched += 1
            self.pool += p.votes["pool"].size > 0
            self.fresh += info.fresh.size > 0
            self.origins.add(p.x)
            self.others.add(info.other)

    def columns(self) -> dict[str, int]:
        """Report coverage and distinct Masses."""
        return {
            "eligible": self.n,
            "matched": self.matched,
            "pool": self.pool,
            "new_pool": self.fresh,
            "origins": len(self.origins),
            "controls": len(self.others),
        }


def match(r: Replies) -> str:
    """Describe which alignments supplied evidence before each fallback."""
    if r.size:
        return "both" if r.alternative else "actual_only"
    return "control_only" if r.alternative else "neither"


type Results = dict[tuple[int, str, str, str], Paired]


def measure(scores: Results, draw: int, t: Case, r: Replies) -> None:
    """Keep all primary comparisons paired, including both patterns of nonresponse."""
    scores[(draw, r.rule, "actual-control", "all")].add(t, r.control, r.actual)
    if draw:
        return
    scores[(draw, r.rule, "actual-base", "all")].add(t, r.base, r.actual)
    scores[(draw, r.rule, "control-base", "all")].add(t, r.base, r.control)
    scores[(draw, r.rule, "actual-control", match(r))].add(t, r.control, r.actual)
    if t.clear:
        scores[(draw, r.rule, "actual-control", "clear")].add(t, r.control, r.actual)
    if r.size and r.size == r.alternative:
        scores[(draw, r.rule, "actual-control", "equal")].add(t, r.control, r.actual)
        scores[(draw, r.rule, "actual-base", "equal")].add(t, r.base, r.actual)
        scores[(draw, r.rule, "control-base", "equal")].add(t, r.base, r.control)


def run(base: Path, split: str) -> None:
    """Verify the controls, match the openings and report all three draws."""
    refs = References(base, split)
    work = base / "prose" / "partners"
    coverage: dict[tuple[int], Sample] = defaultdict(Sample)
    scores: Results = defaultdict(Paired)
    with (work / f"{split}.matched").open("rb") as stream:
        for p in panels(work, split):
            if p.one.width != 1:
                continue
            t = refs.recover(p)
            for draw in range(TRIALS):
                info = read(stream, p, draw)
                coverage[(draw,)].add(p, info)
                if info.other:
                    for reply in ballots(p, info):
                        measure(scores, draw, t, reply)
        if stream.read(1):
            raise ValueError("Extra openings")
    write_table(work / f"{split}.matched-coverage.tsv", "draw", coverage)
    write_table(work / f"{split}.matched.tsv", "draw rule pair scope", scores)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    run(ROOT / "prose" / "pilot" if args.pilot else ROOT, args.split)
