"""Position a short answer and test the proposed statement back at its source."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.inquiries.data import fold
from ai.training.inquiries.respond.forms import positions

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.inquiries.data import Prompt, Words
    from ai.training.inquiries.respond.place import Inventory, Plan

type Counts = tuple[int, int]
type Match = tuple[int, ...]

ZERO = (0, 0)
DIRECTIONS = ("signed", "back", "ahead", "mirror", "pool")
ORDERS = (*DIRECTIONS, "head", "one", "loose")
NAMES = (
    "bare",
    "source",
    "arrange",
    "one",
    "head",
    "loose",
    "reverse",
    "fallback",
    "compact",
)
PAIRED = (
    "original",
    "other",
    "signed",
    "held",
    "given_other",
    "ahead",
    "back",
    "mirror",
    "pool",
)


def overlap(a: Words, b: Words) -> int:
    """Count equal Masses, permitting each occurrence to contribute only once."""
    if not a or not b:
        return 0
    ca = Counter(a)
    cb = Counter(b)
    return sum(min(c, cb[w]) for w, c in ca.items())


def matched(given: Words, wanted: Words) -> Counts:
    """Count the consecutive matches and all matches from one edge of A."""
    continuous = 0
    total = 0
    for i, w in enumerate(wanted[: len(given)]):
        if w == given[i]:
            total += 1
            if continuous == i:
                continuous += 1
    return continuous, total


class Axis(NamedTuple):
    """Two Collections extending away from the proposed answer."""

    left: Words
    right: Words

    def score(self, wanted: Axis) -> Counts:
        """Align the two sides independently but at the same occurrence."""
        a, b = matched(self.left, wanted.left)
        c, d = matched(self.right, wanted.right)
        return a + c, b + d

    def unordered(self, wanted: Axis) -> Counts:
        """Keep the measured extent and every Mass inside. Erase their positions."""
        local = self.left[: len(wanted.left)] + self.right[: len(wanted.right)]
        return 0, overlap(local, wanted.left + wanted.right)


class Site(NamedTuple):
    """Two edges around a short answer with a single position in the passage."""

    axis: Axis
    body: Words
    start: int
    stop: int
    answer: int

    def alternative(self, method: str) -> Axis:
        """Keep the answer fixed, measuring positions from another starting point."""
        left, right = self.axis
        if method == "back":
            return Axis(left[1:], self.body[-1:] + right)
        if method == "ahead":
            return Axis(self.body[:1] + left, right[1:])
        if method == "mirror":
            return Axis(right, left)
        if method in {"signed", "pool"}:
            return self.axis
        raise ValueError(method)


def sites(row: Words, answer: Words, end: str) -> Iterator[Site]:
    """Consider every occurrence, including those spanning internal punctuation."""
    for i in positions(row, answer):
        a = i
        while a > 0 and row[a - 1] != end:
            a -= 1
        j = i + len(answer)
        b = j
        while b < len(row) and row[b] != end:
            b += 1
        stop = b + int(b < len(row))
        yield Site(Axis(row[a:i][::-1], row[j:b]), answer, a, stop, i)


def source(q: Prompt, found: tuple[Site, ...]) -> Words:
    """Show the row around A with the most Masses shared with the question."""
    if not found:
        return ()
    question = fold(q.question)
    best = max(
        found, key=lambda s: overlap(question, fold(q.passage[s.start : s.stop]))
    )
    return q.passage[best.start : best.stop]


class Prepared(NamedTuple):
    """One question arrangement with folded spelling and observed priority."""

    plan: Plan
    axis: Axis
    rank: Match

    @staticmethod
    def build(plan: Plan) -> Prepared:
        """Measure distances from the nearest edge, increasing outward."""
        s = plan.support
        rank = (int(s.complete > 0), len(plan.form.head), s.complete, s.count)
        return Prepared(plan, Axis(fold(plan.left)[::-1], fold(plan.right)), rank)


class Choice(NamedTuple):
    """Winning arrangement, its score, and the passage occurrence."""

    prepared: Prepared
    score: Counts
    site: Site


class Contest:
    """Try each candidate at every occurrence of the proposed answer."""

    def __init__(self, found: tuple[Site, ...]) -> None:
        """Start without a committed choice."""
        self.by_method: dict[str, Choice] = {}
        self.best: dict[str, Match] = {}
        self.found = found

    def prefer(self, method: str, key: Match, choice: Choice) -> None:
        """Preserve the earliest arrangement and site on ties."""
        if key > self.best.get(method, ()):
            self.by_method[method] = choice
            self.best[method] = key

    def add(self, p: Prepared, *, controls: bool) -> None:
        """Count the actual positions before considering changed origins."""
        for s in self.found:
            evidence = s.axis.score(p.axis)
            rank = p.rank[:1] + evidence + p.rank[1:]
            pick = Choice(p, evidence, s)
            self.prefer("signed", rank, pick)
            self.prefer("loose", rank[1:], pick)
            self.prefer("head", p.rank, pick)
            if p.plan.intact:
                self.prefer("one", rank, pick)
            if controls:
                for k in DIRECTIONS[1:]:
                    value = (
                        s.axis.unordered(p.axis)
                        if k == "pool"
                        else s.alternative(k).score(p.axis)
                    )
                    self.prefer(k, p.rank[:1] + value + p.rank[1:], Choice(p, value, s))

    def score(self, method: str) -> Counts:
        """Give no support when a needed observation is absent."""
        c = self.by_method.get(method)
        return c.score if c else ZERO

    def fixed(self, target: Contest) -> Counts:
        """Test this answer under an arrangement from a different candidate."""
        if not self.found or "signed" not in target.by_method:
            return ZERO
        axes = target.by_method["signed"].prepared.axis
        return max(s.axis.score(axes) for s in self.found)

    def place(self, method: str, answer: Words, end: str) -> Words:
        """Preserve the exact question intervals and insert the proposed answer."""
        base = "signed" if method in {"arrange", "reverse"} else method
        if base not in self.by_method:
            return ()
        plan = self.by_method[base].prepared.plan
        if method == "reverse":
            plan = plan.reversed()
        return plan.write(answer, end)


class Draft(NamedTuple):
    """Two possible short answers can suggest different statement arrangements."""

    answer: Words
    contest: Contest

    def say(self, q: Prompt, end: str) -> dict[str, Words]:
        """State the answer in each form while holding the proposed answer fixed."""
        passage = source(q, self.contest.found)
        out = {"bare": self.answer, "source": passage}
        for k in ("arrange", "one", "head", "loose", "reverse"):
            out[k] = self.contest.place(k, self.answer, end)
        out["fallback"] = out["arrange"] or passage
        out["compact"] = out["arrange"] or self.answer
        return out

    def against(self, other: Draft) -> dict[str, Words]:
        """Prefer a better attested placement, preserving the original on ties."""
        out = dict.fromkeys(PAIRED, self.answer)
        if self.answer and other.answer:
            out["other"] = other.answer
            a, b = self.contest, other.contest
            for tag in DIRECTIONS:
                if b.score(tag) > a.score(tag):
                    out[tag] = other.answer
            if b.fixed(a) > a.score("signed"):
                out["held"] = other.answer
            if b.score("signed") > a.fixed(b):
                out["given_other"] = other.answer
        return out


def write(
    inventory: Inventory, q: Prompt, a: Words, b: Words = ()
) -> tuple[Draft, Draft]:
    """Compare both replies against the same training and prompt evidence."""
    p = fold(q.passage)
    end = inventory.record.p_end
    x = Draft(a, Contest(tuple(sites(p, fold(a), end))))
    y = Draft(b, Contest(tuple(sites(p, fold(b), end))))
    if x.contest.found or y.contest.found:
        for plan in inventory.plans(q.question):
            ready = Prepared.build(plan)
            x.contest.add(ready, controls=bool(b))
            y.contest.add(ready, controls=bool(a))
    return x, y
