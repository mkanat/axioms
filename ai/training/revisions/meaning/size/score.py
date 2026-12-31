"""Compare fixed prompts as witnesses and then available replacements increase."""

from __future__ import annotations

from array import array
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

from ai.training.revisions.meaning.positions import DISTINCT, MANY, windows
from ai.training.revisions.meaning.requests import numbers
from ai.training.revisions.meaning.size.run import (
    DEV,
    DIR,
    HEADER,
    METHODS,
    TRAIN,
    key,
    samples,
)

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.revisions.meaning.size.run import Sample

FIELDS = (
    "n issued competing reachable "
    + " ".join(METHODS)
    + " ranked_up ranked_down pages_up pages_down words_up words_down"
    + " step_common_up step_common_down step_ranked_up step_ranked_down"
)


class Target(NamedTuple):
    """One held-out change with zero whenever training has no corresponding form."""

    page: int
    word: str
    x: int
    y: int
    flags: int


def targets() -> list[Target]:
    """Obtain the targets only after issuing the predictions."""
    ids = numbers(TRAIN / "centers")
    return [
        Target(
            w.page,
            w.x.casefold(),
            ids.get(w.x.casefold(), 0),
            ids.get(w.y.casefold(), 0),
            w.flags,
        )
        for w in windows(DEV)
        if w.flags
    ]


class Output(NamedTuple):
    """The coverage and answers of one rule family."""

    x: int
    same: int
    adjacent: int
    offered: int
    answers: tuple[int, ...]

    def matches(self, target: int) -> tuple[bool, ...]:
        """Count misses for every unavailable target, including when the writer abstains."""
        return tuple(y != 0 and y == target for y in self.answers)


def output(path: Path, pairs: set[int]) -> list[Output]:
    """Verify that every answer was available under the named candidate restriction."""
    out: list[Output] = []
    with path.open(encoding="ascii") as f:
        if tuple(next(f).split()) != HEADER:
            raise ValueError("Unexpected projection")
        for line in f:
            x, frames, near, offered, *answers = map(int, line.split())
            if len(answers) != len(METHODS) or any(
                (not y) != (not offered) or (y and key(x, y) not in pairs)
                for y in answers
            ):
                raise ValueError("Coverage or candidate mismatch")
            if offered <= 1 and len(set(answers)) != 1:
                raise ValueError("Different responses with only one choice")
            out.append(Output(x, frames, near, offered, tuple(answers)))
    return out


def inventory(path: Path) -> set[int]:
    """Check that the observer recorded each unordered exchange once."""
    data = array("Q", path.read_bytes())
    seen = set(data)
    if len(seen) != len(data):
        raise ValueError("Duplicate candidate")
    return seen


def validate(r: Target, a: Output, b: Output, c: Output) -> None:
    """Verify monotone exposure as additional pages and candidates enter."""
    if not r.x == a.x == b.x == c.x or not a.offered == b.offered <= c.offered:
        raise ValueError("Constrained choices changed")
    if not a.same <= b.same <= c.same or not a.adjacent <= b.adjacent <= c.adjacent:
        raise ValueError("Lost exterior evidence")
    if a.offered == c.offered and b != c:
        raise ValueError(
            "With equal inventories full evidence should give identical decisions"
        )


def conditions(
    target: Target, small: Output, full: Output, *, known: bool
) -> Iterator[str]:
    """Restrict every stage to the very same prompts for the specified sample."""
    yield "all"
    if target.flags & DISTINCT:
        yield "strict"
    if target.flags & MANY:
        yield "collection"
    if not full.adjacent:
        yield "fresh"
    if known:
        yield "reachable"
    if small.offered > 1:
        yield "competing"
        if small.offered == full.offered:
            yield "constant_pool"


@dataclass(slots=True)
class Counts:
    """Keep exact counts and the paired differences by page and source spelling."""

    total: int = 0
    issued: int = 0
    competing: int = 0
    reachable: int = 0
    exact: list[int] = field(default_factory=lambda: [0] * len(METHODS))
    by_page: Counter[int] = field(default_factory=Counter)
    by_term: Counter[str] = field(default_factory=Counter)
    ranked_up: int = 0
    ranked_down: int = 0
    common_up: int = 0
    common_down: int = 0
    step_up: int = 0
    step_down: int = 0

    def add(self, t: Target, row: Output, previous: Output, *, available: bool) -> None:
        """Separate position advantages within stage from changes between stages."""
        self.total += 1
        self.issued += row.offered > 0
        self.competing += row.offered > 1
        self.reachable += available
        correct = row.matches(t.y)
        before = previous.matches(t.y)
        for i, b in enumerate(correct):
            self.exact[i] += b
        difference = int(correct[1]) - int(correct[0])
        self.by_page[t.page] += difference
        self.by_term[t.word] += difference
        self.ranked_up += difference > 0
        self.ranked_down += difference < 0
        self.common_up += correct[0] > before[0]
        self.common_down += correct[0] < before[0]
        self.step_up += correct[1] > before[1]
        self.step_down += correct[1] < before[1]

    def row(self) -> str:
        """Check equal denominators and report every exact score."""
        if (
            self.exact[1] - self.exact[0] != self.ranked_up - self.ranked_down
            or max(self.exact) > self.reachable
        ):
            raise ValueError("Inconsistent direct claims")
        values = (
            self.total,
            self.issued,
            self.competing,
            self.reachable,
            *self.exact,
            self.ranked_up,
            self.ranked_down,
            sum(v > 0 for v in self.by_page.values()),
            sum(v < 0 for v in self.by_page.values()),
            sum(v > 0 for v in self.by_term.values()),
            sum(v < 0 for v in self.by_term.values()),
            self.common_up,
            self.common_down,
            self.step_up,
            self.step_down,
        )
        return " ".join(map(str, values))


def trial(
    sample: Sample,
    held: list[Target],
    original: list[Output],
    eligible: set[int],
    all_pairs: set[int],
) -> Iterator[str]:
    """Compare admitted observations, all witnesses for the same pairs, and all pairs."""
    rows: dict[tuple[str, str], Counts] = defaultdict(Counts)
    a = output(DIR / (sample.name + ".sample"), eligible)
    b = output(DIR / (sample.name + ".more"), eligible)
    for t, low, more, full in zip(held, a, b, original, strict=True):
        validate(t, low, more, full)
        known = key(t.x, t.y) in eligible
        possible = key(t.x, t.y) in all_pairs
        for group in conditions(t, low, full, known=known):
            rows[(group, "sample")].add(t, low, low, available=known)
            rows[(group, "more")].add(t, more, low, available=known)
            rows[(group, "full")].add(t, full, more, available=possible)
    for (group, stage), tally in rows.items():
        yield f"{sample.group} {sample.width} {group} {stage} {tally.row()}"


def report() -> str:
    """Write a long table with the same method order as the raw projection."""
    held = targets()
    all_pairs = inventory(DIR / "full.pairs")
    full = output(DIR / "full", all_pairs)
    rows = ["block buckets group stage " + FIELDS]
    previous: set[int] = set()
    block = -1
    for sample in samples():
        eligible = inventory(DIR / (sample.name + ".pairs"))
        if sample.group != block:
            previous = set()
            block = sample.group
        if not previous <= eligible <= all_pairs:
            raise ValueError("Lost earlier exchange under expansion")
        rows.extend(trial(sample, held, full, eligible, all_pairs))
        previous = eligible
    return "\n".join(rows) + "\n"


if __name__ == "__main__":
    (DIR / "results").write_text(report(), encoding="ascii")
