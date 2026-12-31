"""Count exact answers and paired changes, keeping complete pages as groups."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from ai.training.recurrence.ledger import SIMPLE, load, records, trials
from ai.training.recurrence.novel import exposures
from ai.training.recurrence.policy import alternatives, use

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.recurrence.ledger import Record, Seq, Trial
    from ai.training.recurrence.novel import Exposure


def has(words: Seq, part: Seq) -> bool:
    """Check whether a proposal simply repeats part of the visible row."""
    return any(
        words[i : i + len(part)] == part for i in range(len(words) - len(part) + 1)
    )


def methods(t: Trial, f: Record) -> dict[str, Seq]:
    """Write the comparisons using only their sealed choices and training support."""
    if (t.row, t.cut) != (int(f["row"]), int(f["cut"])):
        msg = "Mismatched evidence"
        raise ValueError(msg)
    a = t.replies
    v = t.vote("move")
    baseline = a["end_whole"]
    ordinary = (int(f["whole_votes"]), int(t.fixed["sites"]))
    variants = alternatives(v, a["move"], baseline, int(t.data["sites"]), ordinary)
    return {**a, **variants, "shift": t.replace("move", 1)}


@dataclass
class Score:
    """Report horizons with different lengths separately."""

    one: int = 0
    two: int = 0
    three: int = 0
    six: int = 0
    full: int = 0
    change: int = 0
    wins: int = 0
    losses: int = 0
    pages: Counter[int] = field(default_factory=Counter)

    def add(self, row: int, n: int, answer: Seq, reply: Seq, comparison: Seq) -> None:
        """Count paired gains only in the genuine six-token panel."""
        self.one += answer[:1] == reply[:1]
        self.two += n >= 2 and answer[:2] == reply[:2]
        self.three += n >= 3 and answer[:3] == reply[:3]
        hit = answer == reply
        self.full += hit
        if n < 6:
            return
        self.six += hit
        if comparison != reply:
            self.change += 1
            lost = answer == comparison
            self.wins += hit
            self.losses += lost
            if hit or lost:
                self.pages[row] += int(hit) - int(lost)

    def counts(self) -> tuple[int, ...]:
        """Give all counts in the same order as the report."""
        return (
            self.one,
            self.two,
            self.three,
            self.six,
            self.full,
            self.change,
            self.wins,
            self.losses,
            sum(d > 0 for d in self.pages.values()),
            sum(d < 0 for d in self.pages.values()),
        )


@dataclass
class Group:
    """Preserve opportunity counts, including the short positions."""

    one: int = 0
    two: int = 0
    three: int = 0
    six: int = 0
    rows: set[int] = field(default_factory=set)
    long_rows: set[int] = field(default_factory=set)
    scores: dict[str, Score] = field(default_factory=lambda: defaultdict(Score))

    def add(self, t: Trial, p: dict[str, Seq]) -> None:
        """Count all replies against the best direct suffix comparison."""
        n = len(t.answer) - (0 in t.answer)
        self.one += 1
        self.two += n >= 2
        self.three += n >= 3
        self.six += n == 6
        self.rows.add(t.row)
        if n == 6:
            self.long_rows.add(t.row)
        for name, s in p.items():
            self.scores[name].add(t.row, n, t.answer, s, p["end_whole"])

    def show(self, name: str) -> None:
        """Print this panel and the number of contributing pages."""
        print(
            name,
            len(self.rows),
            len(self.long_rows),
            self.one,
            self.two,
            self.three,
            self.six,
        )
        for k, s in self.scores.items():
            print(k, *s.counts())


def groups(
    t: Trial,
    seen: dict[Seq, Exposure],
    events: set[tuple[int, int, int]],
    pages: set[int],
) -> Iterator[str]:
    """Label diagnostics only after the writers have committed to their replies."""
    yield "eligible"
    if t.clear:
        yield "clear"
    if 0 not in t.answer and seen[t.answer].paragraph < 0:
        yield "unseen_target"
    v = t.vote("move")
    if v.step == 6:
        return
    yield "proposed"
    if not use(v):
        return
    yield "selected"
    if t.clear:
        yield "selected_clear"
    w = int(t.data["w"])
    site = (t.row, t.cut + v.step, w)
    if site not in events:
        events.add(site)
        yield "first_event"
    if t.row not in pages:
        pages.add(t.row)
        yield "first_page"
    if v.step + w > 6:
        yield "part"
    elif w > 1:
        yield "multi"
    if v.step == 0:
        yield "now"
    else:
        yield "later"
    if not v.tied and not t.vote("literal").tied:
        yield "no_whole_tie"
    yield from novelty(t, seen)


def novelty(t: Trial, seen: dict[Seq, Exposure]) -> Iterator[str]:
    """Keep new words in X distinct from new combinations in the result."""
    w = int(t.data["w"])
    v = t.vote("move")
    if seen[t.visible[:w]].paragraph < 0:
        yield "new_opening"
    chosen = t.replies["move"]
    if 0 not in chosen:
        yield "issued"
        if seen[chosen].lead < 0:
            yield "new_lead"
        if seen[chosen].paragraph < 0:
            yield "new_full"
            if not has(t.visible, chosen):
                yield "new_any"
                if t.clear:
                    yield "new_clear"
                    if w > 1 and w + v.step <= 6:
                        yield "new_multi"


def run(split: str) -> None:
    """Read fixed tables only. Never pass references to the policy."""
    v = load(split)
    seen = exposures(split)
    totals: dict[str, Group] = defaultdict(Group)
    events: set[tuple[int, int, int]] = set()
    pages: set[int] = set()
    f = records(SIMPLE / f"{split}.evidence")
    for t, evidence in zip(trials(split, v), f, strict=True):
        predictions = methods(t, evidence)
        for key in groups(t, seen, events, pages):
            totals[key].add(t, predictions)
    print("Group pages pages6 openings available2 available3 available6")
    print("Method one two three six full changed6 gains6 losses6 pages+ pages-")
    for k, g in totals.items():
        g.show(k)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    run(parser.parse_args().split)
