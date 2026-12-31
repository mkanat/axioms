"""Find changed spans between two unique shared flanks without using writer alignment."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

from ai.training.editions.write.run import END

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.editions.write.reverse.choose import Form, Plan
    from ai.training.editions.write.reverse.drafts import Stamp
    from ai.training.editions.write.run import Seq

START = "[Start]"


@dataclass
class Boundaries:
    """An index of unambiguous pairs of consecutive Masses."""

    row: Seq
    offsets: dict[Seq, int]

    @classmethod
    def make(cls, x: Seq) -> Boundaries:
        """Keep actual punctuation and mark both ends explicitly."""
        if x[-1] != END or START in x or END in x[:-1]:
            raise ValueError("Missing or misplaced boundary")
        q = (START, *x)
        places: dict[Seq, int] = {(START,): 0, (END,): len(q) - 1}
        for i in range(len(q) - 1):
            key = q[i : i + 2]
            places[key] = -1 if key in places else i
        return cls(q, places)

    def bracket(self, step: Stamp, other: Boundaries) -> Seq | None:
        """Use a flank on each side that occurs just once in each passage."""
        i = step.i + 1
        j = min(i + len(step.x), len(self.row) - 1)
        left = self.row[max(0, i - 2) : i]
        right = self.row[j : j + 2]
        if self.offsets[left] < 0 or self.offsets[right] < 0:
            return None
        u = other.offsets.get(left, -1)
        v = other.offsets.get(right, -1)
        if u < 0 or v < u + len(left):
            return None
        return other.row[u + len(left) : v]


@dataclass
class Local:
    """Separate exact proposals, exact preservation and ambiguous cuts."""

    proposals: int = 0
    decided: int = 0
    correct: int = 0
    preserve: int = 0

    def add(self, *, proposed: bool, original: bool, ok: bool) -> None:
        """Count a cut as decidable independently of exactness."""
        self.proposals += 1
        self.decided += ok
        self.correct += proposed
        self.preserve += original


class Event(NamedTuple):
    """Comparable opportunities for a matched pair."""

    tie: bytes
    exact: bool
    preserve: bool
    accepted: bool


type Tags = tuple[str, str]
type Results = dict[Tags, Local]
type Key = tuple[Form | None, Seq, Seq, tuple[int, ...]]


@dataclass
class Comparisons:
    """Make one-to-one comparisons separately among equal exchanges or equal votes."""

    fields: dict[Key, list[Event]] = field(default_factory=lambda: defaultdict(list))

    def add(self, shape: Form, step: Stamp, outcome: Event) -> None:
        """Control separately for identity and for the numbers of observations."""
        votes = (step.n, step.sites, step.depth)
        self.fields[(shape, (), (), votes)].append(outcome)
        self.fields[(None, step.x, step.y, ())].append(outcome)
        self.fields[(None, step.x, step.y, votes)].append(outcome)

    def pairs(self) -> Iterator[tuple[str, Event, Event]]:
        """Sort within each side by a fixed order and discard unmatched tails."""
        for key, events in self.fields.items():
            if len(events) < 2:
                continue
            name = "votes" if key[0] else "both" if key[3] else "same"
            a = sorted(u for u in events if u.accepted)
            b = sorted(u for u in events if not u.accepted)
            for i in range(min(len(a), len(b))):
                yield name, a[i], b[i]


@dataclass
class Matched:
    """Count matched comparisons where the authorization agrees with what follows."""

    pairs: int = 0
    accepted: int = 0
    rejected: int = 0
    win: int = 0
    loss: int = 0
    a_copy: int = 0
    b_copy: int = 0

    def count(self, x: Event, y: Event) -> None:
        """Keep one-sided successes separate."""
        self.pairs += 1
        self.accepted += x.exact
        self.rejected += y.exact
        self.win += x.exact and not y.exact
        self.loss += y.exact and not x.exact
        self.a_copy += x.preserve
        self.b_copy += y.preserve


def panels(shape: Form, *, clear: bool) -> Iterator[str]:
    """Separate actual lexical introductions from all proposals."""
    yield "all"
    if shape[-1]:
        yield "new"
        if shape[0] != shape[1]:
            yield "different_length"
        if clear:
            yield "clear_new"


@dataclass
class Intervals:
    """Study each changed proposal before any acceptances are applied."""

    counts: Results = field(default_factory=lambda: defaultdict(Local))
    comparisons: Comparisons = field(default_factory=Comparisons)

    def add(self, plan: Plan, gold: Seq, *, clear: bool) -> None:
        """Expose the gold text only for scoring after selection."""
        a = Boundaries.make(plan.item.source)
        b = Boundaries.make(gold)
        for i, change in enumerate(plan.item.changes):
            inside = a.bracket(change, b)
            x = tuple(w for w in change.x if w != END)
            y = tuple(w for w in change.y if w != END)
            event = Event(
                plan.ties[i], inside == y, inside == x, bool(plan.back[i].full)
            )
            if event.exact and event.preserve:
                raise ValueError("Change does not concern the wording")
            if inside is not None and plan.forms[i][-1]:
                self.comparisons.add(plan.forms[i], change, event)
            for panel in panels(plan.forms[i], clear=clear):
                for k, method in enumerate(("full", "draft", "left", "alone")):
                    arm = method if plan.back[i][k] else "reject_" + method
                    self.counts[(panel, arm)].add(
                        proposed=event.exact,
                        original=event.preserve,
                        ok=inside is not None,
                    )

    def matched(self) -> dict[str, Matched]:
        """Give every direction the same set of result fields."""
        counts = {k: Matched() for k in ("votes", "same", "both")}
        for name, x, y in self.comparisons.pairs():
            counts[name].count(x, y)
        return counts
