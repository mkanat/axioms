"""Test visible-prefix novelty and exact passage reuse under paired controls."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

from ai.training.recurrence.broad import fixed
from ai.training.recurrence.ledger import Vote, load, numbers, records, trials
from ai.training.recurrence.measure import Score, has
from ai.training.recurrence.novel import exposures
from ai.training.recurrence.policy import prefer, use
from ai.training.recurrence.structure.collect import METHODS, WORK, Pattern
from ai.training.recurrence.structure.search import patterns_for

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.recurrence.ledger import Record, Seq, Trial
    from ai.training.recurrence.novel import Exposure


class Entry(NamedTuple):
    """Combine a prefix, the nearest-site controls and two novelty checks."""

    trial: Trial
    near: Record
    missing: bool
    new_x: bool

    def opening_groups(self) -> Iterator[str]:
        """Keep groups independent of the proposed output and original answer."""
        yield "eligible"
        if self.trial.clear:
            yield "clear"
        if self.near["gap"] == "0":
            yield "exact"
        if self.near["step"] != "6":
            yield "inserted"
        if self.near["tied"] == "0":
            yield "untied"
        if self.near["votes"] == "1":
            yield "one-vote"
        if self.new_x:
            yield "absent-X"
        if self.missing:
            yield "absent-P"
            if self.new_x:
                yield "both-absent"
            if int(self.near["gap"]) >= 4:
                yield "absent-P-wide"

    def choices(self) -> dict[str, Seq]:
        """Preserve a common literal suffix fallback for both selectivity rules."""
        t = self.trial
        v = Vote(*(int(self.near[x]) for x in ("votes", "tied", "chosen", "step")))
        narrow = numbers(self.near["move"])
        a = t.replies
        suffix = a["end_whole"]
        return {
            "suffix": suffix,
            "literal": a["literal"],
            "after": a["after"],
            "move": a["move"],
            "prefer": prefer(t.vote("move"), a["move"], suffix),
            "first": numbers(self.near["first_move"]),
            "raw": numbers(self.near["raw"]),
            "nearest": narrow,
            "length": numbers(self.near["length"]),
            "ends": numbers(self.near["ends"]),
            "hybrid": prefer(t.vote("move"), a["move"], narrow),
            "pick": prefer(v, narrow, suffix),
        }


def entries(split: str, seen: dict[Seq, Exposure]) -> Iterator[Entry]:
    """Check all three ledgers in order, with the full prefix screen applied last."""
    v = load(split)
    nearest = records(WORK / f"{split}.nearest")
    with (WORK / f"{split}.prefix").open(encoding="utf-8") as opened:
        for t, row, line in zip(trials(split, v), nearest, opened, strict=True):
            if (t.row, t.cut) != (int(row["row"]), int(row["cut"])):
                raise ValueError("Closest-site result belongs to another trial")
            missing = numbers(line)[0] < 0
            x = t.visible[: int(t.data["w"])]
            if missing and int(row["gap"]) == 0:
                raise ValueError("Identical donor cannot have an absent prefix")
            yield Entry(t, row, missing, seen[x].paragraph < 0)


@dataclass
class Panel:
    """Count opportunities and pair the two selective answers within each page."""

    scores: dict[str, Score] = field(default_factory=lambda: defaultdict(Score))
    n: Counter[int] = field(default_factory=Counter)
    pages: set[int] = field(default_factory=set)

    def add(self, entry: Entry, choices: dict[str, Seq]) -> None:
        """Pair all methods with the unconditional closest-site proposal."""
        t = entry.trial
        length = len(t.answer) - int(0 in t.answer)
        for k in (1, 2, 3, 6):
            self.n[k] += k == 1 or length >= k
        if length >= 6:
            self.pages.add(t.row)
        for name, value in choices.items():
            self.scores[name].add(t.row, length, t.answer, value, choices["nearest"])

    def all_openings(self, split: str, subset: int) -> None:
        """Leave ordinary suffix answers unchanged where there is no admitted frame."""
        totals = fixed(split, subset)
        print("all" if subset == 1 else "all-clear", *totals["n"])
        old = self.scores["suffix"].counts()[:5]
        for name, s in self.scores.items():
            new = s.counts()[:5]
            print(
                name,
                *(a - b + c for a, b, c in zip(totals["whole"], old, new, strict=True)),
            )

    def show(self, group: str) -> None:
        """Show counts and paired changes for all response lengths."""
        print(group, len(self.pages), *self.n.values())
        for name, s in self.scores.items():
            print(name, *s.counts())


class Case(NamedTuple):
    """Combine the exact donor check, the independent passage search and outcomes."""

    d: Record
    found: set[str]
    item: Pattern
    entry: Entry

    def categories(self, seen: dict[Seq, Exposure]) -> Iterator[str]:
        """Describe selected output shapes and degrees of support separately."""
        t = self.entry.trial
        h = int(self.d["step"])
        w = len(self.item.x)
        gap = int(self.d["width"])
        yield "returns"
        if t.clear:
            yield "clear"
        if h + w > 6:
            yield "partial"
        elif h + w == 6:
            yield "last"
        else:
            yield "before"
        if gap == 0:
            yield "span-0"
        elif gap == 1:
            yield "span-1"
        elif gap < 4:
            yield "span-2-3"
        else:
            yield "span-4+"
        yield from sorted(self.found)
        if self.d["equal_width"] == "0":
            yield "different-width"
        if self.d["same_length"] == "0":
            yield "different-length"
        if "whole" not in self.found:
            yield from self.unseen(seen)

    def unseen(self, seen: dict[Seq, Exposure]) -> Iterator[str]:
        """Apply the more conservative filters in a fixed order."""
        t = self.entry.trial
        h = int(self.d["step"])
        w = len(self.item.x)
        gap = int(self.d["width"])
        yield "unseen"
        if h + w > 6:
            yield "unseen-partial"
            return
        yield "unseen-complete"
        if self.entry.missing:
            yield "unseen-complete-P"
        if "middle" not in self.found:
            yield "unseen-complete-middle"
        if self.entry.new_x:
            yield "unseen-complete-X"
        if h + w == 6 or not t.clear or gap < 4 or self.d["output_six"] == "0":
            return
        yield "wide"
        p = t.replies[self.d["method"]]
        if seen[p].paragraph >= 0 or has(t.visible, p):
            return
        yield "new"
        if w > 1:
            yield "new-multi"
        if int(self.d["distinct_x"]) >= 2:
            yield "new-distinct"
        if self.d["same_length"] == "0":
            yield "new-length"
        if self.entry.new_x:
            yield "new-X"
        if self.entry.missing:
            yield "new-P"
            if self.entry.new_x:
                yield "new-both"

    def verify(self) -> None:
        """Require agreement between the separate searches wherever forced."""
        t = self.entry.trial
        m = self.d["method"]
        if self.item != Pattern.make(t, m) or (t.row, t.cut) != (
            int(self.d["row"]),
            int(self.d["cut"]),
        ):
            raise ValueError("Inconsistent query order")
        if self.entry.missing and "middle" in self.found:
            raise ValueError("A repeated middle requires a repeated prefix")
        if self.entry.new_x and "literal" in self.found:
            raise ValueError("A literal match requires an observed X")
        if self.d["width"] == "0" and "lead_short" not in self.found:
            raise ValueError("A contributing exact donor must appear as an opening")
        if int(self.d["width"]) < int(self.entry.near["gap"]):
            raise ValueError("A selected donor is closer than the nearest")
        if (self.d["correct"] == "1") != (t.replies[m] == t.answer):
            raise ValueError("Wrong outcome")


@dataclass
class Tally:
    """Track hits, the earliest trial on each page and answer concentration."""

    count: int = 0
    pages: set[int] = field(default_factory=set)
    outcomes: Counter[str] = field(default_factory=Counter)
    hits: set[int] = field(default_factory=set)
    frames: Counter[int] = field(default_factory=Counter)
    earliest: int = 0
    earliest_suffix: int = 0

    def add(self, case: Case) -> None:
        """Compare exact answers on the same selected openings."""
        d = case.d
        page = int(d["row"])
        self.count += 1
        if page not in self.pages:
            self.earliest += int(d["correct"])
            self.earliest_suffix += int(d["suffix"])
        self.pages.add(page)
        if d["correct"] == "1":
            self.hits.add(page)
            self.frames[int(d["frame"])] += 1
        for key in ("correct", "direct", "after", "suffix", "refresh"):
            self.outcomes[key] += int(d[key])
        self.outcomes["nearest"] += (
            numbers(case.entry.near["move"]) == case.entry.trial.answer
        )

    def report(self) -> tuple[int, ...]:
        """Return counts and the maximum number of hits in one five-word frame."""
        return (
            self.count,
            len(self.pages),
            *self.outcomes.values(),
            len(self.hits),
            self.earliest,
            self.earliest_suffix,
            len(self.frames),
            max(self.frames.values(), default=0),
        )


def matched(
    split: str, seen: dict[Seq, Exposure], groups: dict[str, Panel]
) -> Iterator[Case]:
    """Score all eligible openings, retaining return proposals for closer study."""
    patterns = patterns_for(split)
    witness = [
        {k for k, s in r.items() if numbers(s)[0] >= 0}
        for r in records(WORK / f"{split}.locations")
    ]
    cases = records(WORK / f"{split}.cases")
    prev = -1
    for entry in entries(split, seen):
        t = entry.trial
        full = 0 not in t.answer
        answers = entry.choices()
        for group in entry.opening_groups():
            groups[group].add(entry, answers)
        if t.row != prev:
            groups["first"].add(entry, answers)
            prev = t.row
        if full and seen[t.answer].paragraph < 0:
            groups["unseen-target"].add(entry, answers)
            if entry.missing:
                groups["unseen-target-P"].add(entry, answers)
        for method in METHODS:
            if t.vote(method).step < 6:
                d = next(cases)
                n = int(d["number"])
                case = Case(d, witness[n], patterns[n], entry)
                case.verify()
                if full:
                    yield case
    if next(cases, None) is not None:
        raise ValueError("Unconsumed proposals")


def run(split: str) -> None:
    """Reproduce both the output-conditional and prefix-only comparisons."""
    seen = exposures(split)
    panels: dict[str, Panel] = defaultdict(Panel)
    tallies: dict[tuple[str, str], Tally] = defaultdict(Tally)
    with (WORK / f"{split}.detail").open("w", encoding="utf-8") as f:
        print(
            "row",
            "cut",
            "method",
            "correct",
            "selected",
            "categories",
            sep="\t",
            file=f,
        )
        for case in matched(split, seen, panels):
            d = case.d
            method = d["method"]
            groups = list(case.categories(seen))
            chosen = method == "move" and use(case.entry.trial.vote(method))
            print(
                d["row"],
                d["cut"],
                method,
                d["correct"],
                int(chosen),
                ",".join(groups),
                sep="\t",
                file=f,
            )
            for group in groups:
                tallies[(method, group)].add(case)
                if chosen:
                    tallies[("selected", group)].add(case)
    print("group one two three six end_included")
    panels["eligible"].all_openings(split, 1)
    panels["clear"].all_openings(split, 2)
    print("group pages one two three six")
    print("method one two three six end_included changes wins losses pages+ pages-")
    for label, panel in panels.items():
        panel.show(label)
    print(
        "method group n pages correct direct after suffix refresh nearest hit_pages first first_suffix hit_frames largest"
    )
    for key in sorted(tallies):
        print(*key, *tallies[key].report())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    run(parser.parse_args().split)
