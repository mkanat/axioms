"""Count exact rewrites, recovered new words and checks between shared flanks."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.editions.overlap import flagged
from ai.training.editions.write.reverse.choose import MATCHED, Plan, words
from ai.training.editions.write.reverse.drafts import DATA, checked
from ai.training.editions.write.reverse.local import Intervals, Local, Matched
from ai.training.editions.write.run import END, WIDE, arguments

if TYPE_CHECKING:
    from ai.training.editions.write.run import Direction, Seq


def fresh(s: Seq, source: frozenset[str]) -> Counter[str]:
    """Retain only lexical occurrences whose spelling is absent from the source."""
    return Counter(w for w in words(s) if w not in source)


class Result(NamedTuple):
    """Observe correct words and exact continuations for one complete draft."""

    edits: int
    issued: int
    matched: int
    six: bool
    exact: bool


@dataclass
class Whole:
    """Aggregate one method and compare its responses with full reversal."""

    rows: int = 0
    edits: int = 0
    issued: int = 0
    wanted: int = 0
    matched: int = 0
    needed6: int = 0
    six: int = 0
    exact: int = 0
    different: int = 0
    rewritten: int = 0
    new: int = 0
    recovered: int = 0
    two: int = 0
    delivered: int = 0
    opportunities: int = 0
    word_up: int = 0
    word_down: int = 0
    six_up: int = 0
    six_down: int = 0
    exact_up: int = 0
    exact_down: int = 0

    def count(self, row: Row, method: str) -> None:
        """Use Full as the reference point in all paired differences."""
        y = row.expected
        a = row.values[method]
        b = row.values["full"]
        if method in MATCHED and (a.issued, a.edits) != (b.issued, b.edits):
            raise ValueError("Unequal numbers of changes or words")
        self.rows += 1
        self.edits += a.edits
        self.issued += a.issued
        self.wanted += row.wanted.total()
        self.matched += a.matched
        self.needed6 += len(y) > WIDE
        self.six += a.six
        self.exact += a.exact
        self.different += row.source != y
        self.rewritten += a.exact and row.source != y
        self.new += bool(row.wanted)
        self.recovered += a.exact and bool(row.wanted)
        self.two += len(row.wanted) > 1
        self.delivered += a.exact and len(row.wanted) > 1
        self.opportunities += row.sent[method] != row.sent["full"]
        self.word_up += a.matched < b.matched
        self.word_down += a.matched > b.matched
        self.six_up += a.six < b.six
        self.six_down += a.six > b.six
        self.exact_up += a.exact < b.exact
        self.exact_down += a.exact > b.exact


@dataclass
class Row:
    """All answers to one request and the separately observed reference."""

    source: Seq
    expected: Seq
    wanted: Counter[str]
    sent: dict[str, Seq]
    values: dict[str, Result]

    @classmethod
    def evaluate(cls, plan: Plan, expected: Seq) -> Row:
        """Match new occurrences one to one without using an alignment to grade them."""
        active = frozenset(plan.item.source)
        wanted = fresh(expected, active)
        row = cls(plan.item.source, expected, wanted, {}, {})
        cache: dict[Seq, tuple[int, int]] = {}
        for method, kept, p in plan.answers():
            row.sent[method] = p
            if p not in cache:
                new = fresh(p, active)
                cache[p] = new.total(), (new & wanted).total()
            six = len(expected) > WIDE and p[:WIDE] == expected[:WIDE]
            row.values[method] = Result(len(kept), *cache[p], six, p == expected)
        return row


def evaluate(
    direction: Direction, split: str, excluded: set[int]
) -> tuple[dict[str, Whole], Intervals]:
    """Reopen actual references only after inspecting the proposals."""
    scores: dict[str, Whole] = defaultdict(Whole)
    intervals = Intervals()
    data = zip(checked(direction, split), direction.examples(split), strict=True)
    for i, ((item, back), (a, b)) in enumerate(data):
        if item.source != (*a, END):
            raise ValueError("Source mismatch")
        plan = Plan.prepare(i, item, back)
        row = Row.evaluate(plan, (*b, END))
        for name in row.values:
            scores[name].count(row, name)
        intervals.add(plan, row.expected, clear=i not in excluded)
    return scores, intervals


def run(split: str, jobs: list[Direction]) -> None:
    """Keep raw per-direction numerators available for every comparison."""
    excluded = flagged(split)
    if split == "test":
        excluded.update(flagged(split, "dev"))
    scope = split if len(jobs) > 1 else f"{split}.{jobs[0].name}"
    with (
        (DATA / f"{scope}.whole.tsv").open("w", encoding="utf-8") as whole,
        (DATA / f"{scope}.local.tsv").open("w", encoding="utf-8") as local,
        (DATA / f"{scope}.paired.tsv").open("w", encoding="utf-8") as paired,
    ):
        print("direction", "method", *vars(Whole()), sep="\t", file=whole)
        print("direction", "group", "decision", *vars(Local()), sep="\t", file=local)
        print("direction", "condition", *vars(Matched()), sep="\t", file=paired)
        for d in jobs:
            scores, intervals = evaluate(d, split, excluded)
            print(split, d.name, flush=True)
            for name, m in scores.items():
                print(d.name, name, *vars(m).values(), sep="\t", file=whole)
            for key, count in sorted(intervals.counts.items()):
                print(d.name, *key, *vars(count).values(), sep="\t", file=local)
            for label, p in intervals.matched().items():
                print(d.name, label, *vars(p).values(), sep="\t", file=paired)


if __name__ == "__main__":
    run(*arguments(__doc__))
