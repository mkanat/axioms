"""Compare later occurrences at the true position and the writer's own position."""

from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import dataclass
from typing import TYPE_CHECKING, NamedTuple

from ai.training.editions.write.repeat.cases import DATA, Truth
from ai.training.editions.write.repeat.run import ARMS, replies, select
from ai.training.editions.write.run import END, WIDE
from ai.training.editions.write.score import Exposure
from ai.training.editions.write.start import starts

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.editions.write.repeat.cases import Case
    from ai.training.editions.write.repeat.run import Response
    from ai.training.editions.write.run import Direction, Seq


FOCUS = ARMS.index("memory")


class Context(NamedTuple):
    """Status of a proposed rewrite before and at its second source occurrence."""

    free: bool
    active: bool
    reached: bool
    voted: bool
    correct_prior: bool
    noisy: bool
    reference: Seq
    at: int
    current: int

    @classmethod
    def read(cls, t: Case, r: Response, truth: Truth | None) -> Context:
        """Retain only the ordinary draft to determine where proposals begin."""
        p = r.earlier
        j = r.current
        at = -1 if truth is None else truth.second
        x = r.answer[0]
        right = truth is not None and p >= 0 and t.y[truth.first] == x[p]
        return cls(
            not t.q.prefix,
            p >= 0 and j >= 0,
            j >= 0,
            bool(r.n_link),
            right,
            at >= 0 and j >= 0 and t.y[:at] != x[:j],
            (*t.y, END),
            at,
            j,
        )


@dataclass
class Overall:
    """Numbers of complete responses and opportunities affected."""

    n: int = 0
    reached: int = 0
    eligible: int = 0
    approved: int = 0
    altered: int = 0
    exact: int = 0
    wins: int = 0
    losses: int = 0

    def add(self, r: Response, c: Context, y: Seq) -> None:
        """Count each first-to-second request only once per arm."""
        self.n += 1
        self.reached += c.reached
        self.eligible += c.active
        self.approved += c.voted
        self.altered += y != r.answer[0]
        correct = y == c.reference
        focus = r.answer[FOCUS] == c.reference
        self.exact += correct
        self.wins += focus and not correct
        self.losses += correct and not focus


class Hit(NamedTuple):
    """Check from the actual cursor even after earlier mistakes."""

    word: bool
    two: bool
    six: bool

    @classmethod
    def obtain(cls, c: Context, y: Seq) -> Hit:
        """Count a skipped source origin as a miss."""
        a, b = c.at, c.current
        gold = c.reference
        if a < 0 or b < 0:
            return cls(word=False, two=False, six=False)
        return cls(
            y[b] == gold[a],
            len(gold) > a + 2 and y[b : b + 2] == gold[a : a + 2],
            len(gold) > a + WIDE and y[b : b + WIDE] == gold[a : a + WIDE],
        )


@dataclass
class Score:
    """Report localized and whole successes separately."""

    n: int = 0
    reached: int = 0
    prior: int = 0
    accepted: int = 0
    n2: int = 0
    n6: int = 0
    word: int = 0
    both: int = 0
    two: int = 0
    six: int = 0
    entire: int = 0
    w_up: int = 0
    w_down: int = 0
    two_up: int = 0
    two_down: int = 0
    six_up: int = 0
    six_down: int = 0

    def add(self, c: Context, y: Seq, p: Hit, focus: Hit) -> None:
        """Compare the ordinary request and its alternatives on the identical target."""
        self.n += 1
        self.reached += c.reached
        self.prior += c.correct_prior
        self.accepted += c.voted
        self.n2 += len(c.reference) > c.at + 2
        self.n6 += len(c.reference) > c.at + WIDE
        self.word += p.word
        self.both += c.correct_prior and p.word
        self.two += p.two
        self.six += p.six
        self.entire += c.reference == y
        self.w_up += focus.word and not p.word
        self.w_down += p.word and not focus.word
        self.two_up += focus.two and not p.two
        self.two_down += p.two and not focus.two
        self.six_up += focus.six and not p.six
        self.six_down += p.six and not focus.six


def selection(t: Case, q: Truth, c: Context, ex: Exposure) -> Iterator[str]:
    """Keep changes to a different word separate from actual agreement."""
    left, right = q
    yield "located"
    yield "same" if t.y[left] == t.y[right] else "different"
    if t.y[left] != t.y[right]:
        yield "literal" if t.y[right] == t.q.x[t.q.i] else "third"
    if c.correct_prior:
        yield "known"
        if c.noisy:
            yield "known_noisy"
    if c.noisy:
        yield "noisy"
    if t.row not in ex.flags:
        yield "clear"
    if right - left > WIDE:
        yield "far"
        if c.correct_prior and c.noisy:
            yield "known_noisy_far"
        if (
            len(t.y) - right >= WIDE
            and " ".join(t.y[right : right + WIDE]) not in ex.seen
        ):
            yield "far_unseen"
    if c.voted:
        yield "accepted"


def openings(t: Case, ex: Exposure) -> Iterator[str]:
    """Read all real positions after a near opening without checking reference flanks."""
    k = len(t.q.prefix)
    yield "opening"
    if t.row not in ex.flags:
        yield "opening_clear"
    if k - t.q.prior > WIDE:
        yield "opening_far"
        if len(t.y) - k >= WIDE and " ".join(t.y[k : k + WIDE]) not in ex.seen:
            yield "opening_far_unseen"


def count(
    local: dict[tuple[str, str, str], Score],
    t: Case,
    r: Response,
    condition: Context,
    panels: Iterator[str],
) -> None:
    """Record exact writing from a cursor even if earlier writing drifted."""
    choices = [Hit.obtain(condition, y) for y in r.answer]
    for panel in panels:
        for name, x, p in zip(ARMS, r.answer, choices, strict=True):
            local[(t.kind, panel, name)].add(condition, x, p, choices[FOCUS])


def study(
    d: Direction, split: str, ex: Exposure
) -> tuple[dict[tuple[str, str], Overall], dict[tuple[str, str, str], Score]]:
    """Confirm the unaltered first draft using all original requests from Start."""
    initial = {r.row: r.strong for r in starts(d, split)}
    totals: dict[tuple[str, str], Overall] = defaultdict(Overall)
    local: dict[tuple[str, str, str], Score] = defaultdict(Score)
    for t, r in replies(d, split):
        q = t.locate()
        condition = Context.read(t, r, q)
        if condition.free and r.answer[0] != initial[t.row]:
            raise ValueError("Original draft changed")
        for name, out in zip(ARMS, r.answer, strict=True):
            totals[(t.kind, name)].add(r, condition, out)
        if t.kind == "near" and len(t.y) > len(t.q.prefix):
            start = Truth(t.q.prior, len(t.q.prefix))
            count(local, t, r, Context.read(t, r, start), openings(t, ex))
        if q is not None:
            count(local, t, r, condition, selection(t, q, condition, ex))
    return totals, local


def run(split: str) -> None:
    """Compute natural counts for all requested pairs."""
    ex = Exposure.build(split, words_only=False)
    with (
        (DATA / f"{split}.whole.tsv").open("w", encoding="utf-8") as complete,
        (DATA / f"{split}.local.tsv").open("w", encoding="utf-8") as local,
    ):
        print("direction", "start", "method", *vars(Overall()), sep="\t", file=complete)
        print(
            "direction",
            "start",
            "panel",
            "method",
            *vars(Score()),
            sep="\t",
            file=local,
        )
        for d in select(split):
            summary, matches = study(d, split, ex)
            for key, v in summary.items():
                print(d.name, *key, *vars(v).values(), sep="\t", file=complete)
            for k, counts in matches.items():
                print(d.name, *k, *vars(counts).values(), sep="\t", file=local)
            print(split, d.name, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    run(parser.parse_args().split)
