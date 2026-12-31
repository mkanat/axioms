"""Compare every reported pilot scope and check repeated complete openings."""

from __future__ import annotations

import csv
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from ai.training.prose.joint.alternatives.check.pilot import (
    RECORD,
    SCRATCH,
    STUDY,
    load,
    offered,
)
from ai.training.prose.joint.alternatives.check.replay import Cut, View

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

    from ai.training.prose.joint.alternatives.check.replay import (
        Trial,
        Words,
    )


@dataclass
class Pairs:
    """Tally two simultaneous claims independently for each article."""

    signs: Counter[int] = field(default_factory=Counter)
    table: Counter[tuple[bool, bool]] = field(default_factory=Counter)

    def add(self, page: int, *, old: bool, new: bool) -> None:
        """Keep every observation, including ties."""
        self.signs[page] += int(new) - int(old)
        self.table[(old, new)] += 1

    def values(self) -> tuple[int, ...]:
        """Flatten the contingency table into the reported field order."""
        gain = self.table[(False, True)]
        loss = self.table[(True, False)]
        same = self.table[(True, True)]
        return (
            self.table.total(),
            len(self.signs),
            loss + same,
            gain + same,
            gain,
            loss,
            sum(x > 0 for x in self.signs.values()),
            sum(x < 0 for x in self.signs.values()),
        )


def groups(flags: int, *, repeated: bool, different: bool) -> Iterator[str]:
    """Include both misses only when neither ballot recovered this author."""
    miss = not flags & 24
    for name, take in (
        ("all", True),
        ("repeated", repeated),
        ("alternative", different),
        ("new", flags & 2),
        ("new_repeated", flags & 2 and repeated),
        ("letters", flags & 4),
    ):
        if take:
            yield name
            if miss:
                yield "miss" if name == "all" else name + "_miss"
    if flags & 1:
        yield "first_change"
    if flags & 64:
        yield "first_miss"
    if not flags & 8:
        yield "old_miss"
    if not flags & 16:
        yield "new_answer_miss"


def questions(
    answers: Sequence[Words], choice: Trial, data: Sequence[int], view: View
) -> Iterator[tuple[str, bool, bool]]:
    """Read the actual text of every individual witness and displaced comparison."""
    prior = view.old(choice)
    joint = choice.proposed
    author = answers[choice.cut.number]
    a = author == prior
    b = author == joint
    old, new, first, other = data[3:7]
    yield "author", a, b
    yield "other", old > 0, new > 0
    yield "two_others", old > 1, new > 1
    yield "either", a or old > 0, b or new > 0
    yield "author_or_two", a or old > 1, b or new > 1
    if first:
        value = answers[first - 1]
        yield "earliest", value == prior, value == joint
        if other:
            shifted = answers[other - 1]
            yield "matched", value == prior, value == joint
            yield "displaced", shifted == prior, shifted == joint
            yield "old_exact_over_displaced", shifted == prior, value == prior
            yield "new_exact_over_displaced", shifted == joint, value == joint
            yield "author_exact_over_displaced", shifted == author, value == author


def invariant(cuts: Sequence[Cut], trials: Sequence[Trial], view: View) -> int:
    """Check all eligible occurrences of each changed whole opening."""
    scored = {
        t.cut.number: (view.old(t), t.proposed)
        for t in trials
        if view.old(t) != t.proposed and t.cut.reply(view.horizon)
    }
    prefixes = {cuts[i].context(five=False): pair for i, pair in scored.items()}
    subset = {
        c.number: prefixes[key]
        for c in cuts
        if c.reply(view.horizon) and (key := c.context(five=False)) in prefixes
    }
    if scored != subset:
        raise ValueError("Incomplete or inconsistent choices for one opening")
    return len(prefixes)


def verify(cuts: Sequence[Cut], trials: Sequence[Trial], view: View) -> int:
    """Compare the set of all observed cells and every signed count."""
    name = ("five" if view.five else "whole") + f".{view.horizon}"
    indexed = {t.cut.number: t for t in trials}
    answers = [c.reply(view.horizon) for c in cuts]
    rows: dict[tuple[str, str, str], Pairs] = defaultdict(Pairs)
    for i, page, flags, *proofs in RECORD.iter_unpack((SCRATCH / name).read_bytes()):
        for scope, proof in (("all", proofs[:9]), ("clear", proofs[9:])):
            if scope == "clear" and not flags & 32:
                continue
            other = proof[1] - int(proof[2] > 0) > 0
            metrics = tuple(questions(answers, indexed[i], proof, view))
            for label in groups(flags, repeated=bool(proof[0]), different=other):
                for target, old, new in metrics:
                    rows[(scope, label, target)].add(page, old=old, new=new)

    n = len(rows)
    with (STUDY / "pilot" / f"{name}.tsv").open(encoding="utf-8") as stream:
        source = csv.reader(stream, delimiter="\t")
        next(source)
        for scope, label, metric, *counts in source:
            got = rows.pop((scope, label, metric)).values()
            if tuple(map(int, counts)) != got:
                raise ValueError((scope, label, metric, got, counts))
    if rows:
        raise ValueError("Unreported comparison")
    return n


def main() -> None:
    """Reconstruct and check the full-opening invariant and all public columns."""
    train, rows, _ = load()
    cuts = [Cut(row, n) for row in rows for n in range(1, len(row.words) + 1)]
    for h in (1, 6):
        trials = offered(h, rows, train)
        print(
            h,
            invariant(cuts, trials, View(h, five=False)),
            "distinct complete openings",
        )
        for view in (View(h, five=False), View(h, five=True)):
            print(view, verify(cuts, trials, view), "panels matched")


if __name__ == "__main__":
    main()
