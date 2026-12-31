"""Compare reference and placement agreement in both directions after writing."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from ai.training.prose.opening.interior.meaning.ledger import CLEAR, FIRST
from ai.training.prose.opening.interior.meaning.placement.outcomes import outcomes
from ai.training.prose.opening.interior.meaning.placement.run import HERE

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.prose.opening.interior.meaning.ledger import Question
    from ai.training.prose.opening.interior.meaning.placement.outcomes import (
        Candidate,
        Event,
    )
    from ai.training.prose.opening.ledger import Tokens


@dataclass
class Contrast:
    """Paired outcomes with signs by article and spelling."""

    n: int = 0
    changes: int = 0
    a: int = 0
    b: int = 0
    win: int = 0
    loss: int = 0
    pages: Counter[int] = field(default_factory=Counter)
    words: Counter[int] = field(default_factory=Counter)

    def add(self, q: Question, *, different: bool, yes: bool, control: bool) -> None:
        """Count which of the two positions has the agreement under test."""
        self.n += 1
        self.changes += different
        self.a += yes
        self.b += control
        if yes != control:
            self.win += yes
            self.loss += control
            self.pages[q.page] += yes - control
            self.words[q.word] += yes - control

    def totals(self) -> Tokens:
        """Keep repeated placement gains distinct from breadth across spellings."""
        if (
            self.win + self.b != self.loss + self.a
            or self.win + self.loss > self.changes
        ):
            raise ValueError("Inconsistent paired comparisons")
        return (
            self.n,
            self.changes,
            self.a,
            self.b,
            self.win,
            self.loss,
            sum(n > 0 for n in self.pages.values()),
            sum(n < 0 for n in self.pages.values()),
            sum(n > 0 for n in self.words.values()),
            sum(n < 0 for n in self.words.values()),
            max(self.words.values(), default=0),
            min(self.words.values(), default=0),
        )


@dataclass
class All:
    """Counts invariant under exchanging the roles of the two outcomes."""

    n: int = 0
    positive: int = 0
    negative: int = 0
    tied: int = 0
    neither: int = 0
    wins: int = 0
    losses: int = 0
    largest: int = 0

    def add(self, v: Event, k: int) -> None:
        """Each article contributes one before counting pairs in this one opportunity."""
        if k == 6 and (len(v.answer) < 6 or not v.answer[-1]):
            return
        self.n += 1
        cells = Counter((x.same, x.words[:k] == v.answer[:k]) for x in v.choices)
        better = cells[(True, True)] * cells[(False, False)]
        worse = cells[(True, False)] * cells[(False, True)]
        self.positive += better > worse
        self.negative += better < worse
        self.tied += better == worse and better > 0
        self.neither += not (better or worse)
        self.wins += better
        self.losses += worse
        self.largest = max(self.largest, better + worse)

    def totals(self) -> Tokens:
        """Report signs by opportunity first, then raw pair totals."""
        return (
            self.n,
            self.positive,
            self.negative,
            self.tied,
            self.neither,
            self.wins,
            self.losses,
            self.largest,
        )


def comparable(
    same: list[Candidate], different: list[Candidate]
) -> tuple[Candidate, Candidate] | None:
    """Choose the first feasible cross-key pair at equal M and centered agreement."""
    index: dict[tuple[int, int], Candidate] = {}
    for x in different:
        index.setdefault(x.equal_scores(), x)
    for y in same:
        if match := index.get(y.equal_scores()):
            return y, match
    return None


def parts(
    v: Event, same: list[Candidate], different: list[Candidate], *, first: bool
) -> Iterator[str]:
    """Describe the earlier position and popularity before comparing the replies."""
    yield "earliest"
    if first:
        yield "first_page"
    yield "first_row" if v.q.flags & FIRST else "later_row"
    if v.q.flags & CLEAR:
        yield "clear"
    if v.unseen:
        yield "new"
    n = len(same)
    other = max(Counter(x.v.key for x in different).values())
    yield "popular" if n > other else "tied" if n == other else "rare"


@dataclass
class Panel:
    """One relation, retaining the earlier ambiguity cohort before matching."""

    n: int = 0
    available: int = 0
    both: int = 0
    words: set[int] = field(default_factory=set)
    pages: set[int] = field(default_factory=set)
    paired: dict[str, Contrast] = field(default_factory=lambda: defaultdict(Contrast))
    pairs1: All = field(default_factory=All)
    pairs6: All = field(default_factory=All)
    last: int = -1

    def proposals(self, v: Event, label: str, a: Candidate, b: Candidate) -> None:
        """Compare one and six positions of two fixed proposals."""
        self.paired[label + "_next"].add(
            v.q,
            different=a.words[0] != b.words[0],
            yes=a.words[0] == v.answer[0],
            control=b.words[0] == v.answer[0],
        )
        if len(v.answer) == 6 and v.answer[-1]:
            self.paired[label + "_six"].add(
                v.q,
                different=a.words != b.words,
                yes=a.words == v.answer,
                control=b.words == v.answer,
            )

    def labels(self, v: Event, label: str, a: Candidate, b: Candidate) -> None:
        """Check destination agreement with the observed author reference."""
        self.paired[label + "_label"].add(
            v.q, different=a.v.key != b.v.key, yes=a.same, control=b.same
        )

    def rank(self, v: Event) -> None:
        """Use the same representatives for every within-occurrence text score."""
        a = max(v.choices, key=lambda x: x.v.aligned)
        b = max(v.choices, key=lambda x: x.v.reverse)
        for label, x in (
            ("reverse", b),
            ("mass", max(v.choices, key=lambda y: y.v.mass)),
            ("order", v.choices[0]),
        ):
            self.labels(v, label, a, x)
            self.proposals(v, label, a, x)
        if a.same != b.same:
            self.proposals(v, "won" if a.same else "lost", a, b)
        for six in (False, True):
            if pair := v.reciprocal(six=six):
                self.labels(v, "from_six" if six else "from_next", *pair)

    def add(self, v: Event) -> None:
        """Keep first opportunities independent of destination availability and horizon."""
        self.n += 1
        self.available += v.available
        self.pairs1.add(v, 1)
        self.pairs6.add(v, 6)
        self.rank(v)
        same, diff = v.pair()
        if not (same and diff):
            return
        self.both += 1
        self.words.add(v.q.word)
        self.pages.add(v.q.page)
        for label in parts(v, same, diff, first=self.last != v.q.page):
            self.proposals(v, label, same[0], diff[0])
        self.last = v.q.page
        self.proposals(
            v,
            "center",
            max(same, key=lambda x: x.v.aligned),
            max(diff, key=lambda x: x.v.aligned),
        )
        if pair := comparable(same, diff):
            self.proposals(v, "equal", *pair)

    def verify(self) -> None:
        """Check primary, conditional and all-pairs denominators."""
        count = {name: c.n for name, c in self.paired.items()}
        if not self.both <= self.available <= self.n or self.n != self.pairs1.n:
            raise ValueError("Wrong reference coverage")
        if count.get("first_page_next", 0) != len(self.pages):
            raise ValueError("Wrong first-page comparison")
        for names in (
            ("earliest",),
            ("popular", "tied", "rare"),
            ("first_row", "later_row"),
        ):
            if sum(count.get(x + "_next", 0) for x in names) != self.both:
                raise ValueError("Wrong placement groups")
        p = self.paired["reverse_label"]
        if (p.n, p.win, p.loss) != (
            self.n,
            count.get("won_next", 0),
            count.get("lost_next", 0),
        ):
            raise ValueError("Wrong conditional comparisons")
        for key, g in (("reverse_next", self.pairs1), ("reverse_six", self.pairs6)):
            if (
                count.get(key, 0) != g.n
                or g.n != g.positive + g.negative + g.tied + g.neither
            ):
                raise ValueError("Wrong pair total")

    def show(self, label: str) -> None:
        """Preserve coverage, opportunity signs and named contrasts separately."""
        print(
            "panel",
            label,
            self.n,
            self.available,
            self.both,
            len(self.pages),
            len(self.words),
        )
        print("pairs1", *self.pairs1.totals())
        print("pairs6", *self.pairs6.totals())
        for name, c in sorted(self.paired.items()):
            print(name, *c.totals())


def run(split: str) -> None:
    """Reproduce the earlier count of ambiguous cases with a matching key available."""
    panels: dict[str, Panel] = defaultdict(Panel)
    for key, v in outcomes(split):
        panels[key].add(v)
    prior = (
        (HERE.parent / f"{split}-report.txt").read_text(encoding="ascii").splitlines()
    )
    counts = {
        r[1]: (int(r[2]), int(r[6]))
        for r in (line.split() for line in prior)
        if r[0] == "panel" and r[1].endswith(("_main", "_leaders"))
    }
    if counts != {name: (p.n, p.available) for name, p in panels.items()}:
        raise ValueError("Changed reference opportunities")
    print("panel name ambiguous possible both pages words")
    print("pairs n positive negative tied neither gains losses max_pairs")
    print(
        "comparison n changed a b gains losses pages_up pages_down words_up words_down word_max word_min"
    )
    for label, panel in sorted(panels.items()):
        panel.verify()
        panel.show(label)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    run(parser.parse_args().split)
