"""Measure discrimination between proposed assignments and across disjoint sources."""

from __future__ import annotations

from itertools import pairwise
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.scale.reach.exposure import MEMBERS, TRAJECTORIES, membership
from ai.training.prose.scale.reach.facts import DRAWS, POOLS, A, B
from ai.training.prose.scale.reach.panels import CONTROLS, CRITERIA
from ai.training.prose.scale.reach.questions import HALVES

if TYPE_CHECKING:
    from ai.training.prose.scale.reach.exposure import Series
    from ai.training.prose.scale.reach.panels import Output, Panel

TRIALS = DRAWS[:15]
CONTRASTS = tuple(
    dict.fromkeys(
        (
            *TRAJECTORIES,
            *pairwise(POOLS),
            *zip(A, POOLS, strict=True),
            *zip(B, POOLS, strict=True),
            (POOLS[0], "full"),
        )
    )
)


class Assignments(NamedTuple):
    """The four possible answers of a membership test to two assignments."""

    neither: int
    original: int
    exchanged: int
    both: int

    @classmethod
    def observe(cls, actual: int, swapped: int) -> Assignments:
        """Distinguish the two sources of ties."""
        return cls(
            ~(actual | swapped), actual & ~swapped, swapped & ~actual, actual & swapped
        )

    def counts(self, rows: int) -> tuple[int, ...]:
        """Require exactly one outcome for every surviving exchange."""
        out = tuple((m & rows).bit_count() for m in self)
        if sum(out) != rows.bit_count():
            raise ValueError("Assignment partition changed")
        return out

    def steps(self, later: Assignments, rows: int) -> tuple[int, ...]:
        """Fully enumerate the transitions possible when adding observations."""
        out = tuple(
            (m & rows).bit_count()
            for m in (
                self.neither & later.neither,
                self.neither & later.original,
                self.neither & later.exchanged,
                self.neither & later.both,
                self.original & later.original,
                self.original & later.both,
                self.exchanged & later.exchanged,
                self.exchanged & later.both,
                self.both & later.both,
            )
        )
        if sum(out) != rows.bit_count():
            raise ValueError("An admitted assignment disappeared")
        return out


def exchange(p: Panel) -> Series:
    """Compare both original placements to the exchange on the same two articles."""
    yield ("depth", "scope", "criterion", "draw", "n", *Assignments._fields)
    for scope, rows in p.links.screens(p.depth):
        for rule in CONTROLS:
            for draw in TRIALS:
                m = Assignments.observe(
                    p.links.actual.mask(rule, draw), p.links.swap.mask(rule, draw)
                )
                yield (p.depth, scope, rule, draw, rows.bit_count(), *m.counts(rows))


def transitions(p: Panel) -> Series:
    """Separate newly distinguishable positions from the loss of a distinction."""
    yield (
        "depth",
        "scope",
        "criterion",
        "from",
        "to",
        "n",
        "stay_neither",
        "gain_original",
        "gain_exchanged",
        "admit_both",
        "keep_original",
        "lose_original",
        "keep_exchanged",
        "lose_exchanged",
        "stay_both",
    )
    for scope, rows in p.links.screens(p.depth):
        for rule in CONTROLS:
            states = {
                t: Assignments.observe(
                    p.links.actual.mask(rule, t), p.links.swap.mask(rule, t)
                )
                for t in TRIALS
            }
            for before, after in CONTRASTS:
                yield (
                    p.depth,
                    scope,
                    rule,
                    before,
                    after,
                    rows.bit_count(),
                    *states[before].steps(states[after], rows),
                )


def real(out: Output, rows: int) -> int:
    """Remove only the writer's own abstentions or shorter outputs."""
    return rows & ~(out.flags.take(0) | out.flags.take(1))


def opposite(p: Panel) -> Series:
    """Look in B for support of A's output and in A for support of B's."""
    yield (
        "depth",
        "scope",
        "writer",
        "criterion",
        "n",
        "both_real",
        "one_right",
        "a_right",
        "b_right",
        "neither",
        "right_only",
        "wrong_only",
        "both",
    )
    for scope, rows in p.main_screens():
        for writer in p.rules:
            a = p.issued[("a2", writer)]
            b = p.issued[("b2", writer)]
            complete = real(a, rows) & real(b, rows)
            x = a.flags.take(2)
            y = b.flags.take(2)
            keep = complete & (x ^ y)
            for k in CRITERIA:
                one = a.out.mask(k, "b2")
                two = b.out.mask(k, "a2")
                status = Assignments.observe(
                    (x & one) | (y & two), (x & two) | (y & one)
                )
                yield (
                    p.depth,
                    scope,
                    writer,
                    k,
                    rows.bit_count(),
                    complete.bit_count(),
                    keep.bit_count(),
                    (keep & x).bit_count(),
                    (keep & y).bit_count(),
                    *status.counts(keep),
                )


def issued(p: Panel) -> Series:
    """Check each emitted proposal on its own words and classify later retention."""
    yield (
        "depth",
        "scope",
        "writer",
        "draw",
        "n",
        "abstain",
        "early",
        "real",
        "correct",
        "retained",
        "kept_right",
        "kept_wrong",
        "in_own",
        "only_article",
        "late",
        "novel",
        "late_right",
        "novel_right",
        "late_retained",
        "novel_retained",
    )
    for scope, rows in p.main_screens():
        for (tag, writer), r in p.issued.items():
            full = real(r, rows)
            hit, keep = r.flags.take(2), r.flags.take(3)
            own = r.out.mask("target", tag)
            history = r.out.mask("target", "h")
            article = history & ~own
            unseen = ~(own | history)
            late = unseen & r.out.mask("target", "full")
            novel = unseen & ~late
            counts = tuple(
                (m & full).bit_count()
                for m in (
                    full,
                    hit,
                    keep,
                    hit & keep,
                    keep & ~hit,
                    own,
                    article,
                    late,
                    novel,
                    late & hit,
                    novel & hit,
                    late & keep,
                    novel & keep,
                )
            )
            if sum(counts[5:9]) != counts[0]:
                raise ValueError("Missing answer source")
            yield (
                p.depth,
                scope,
                writer,
                tag,
                rows.bit_count(),
                (rows & r.flags.take(0)).bit_count(),
                (rows & r.flags.take(1)).bit_count(),
                *counts,
            )


def emitted(p: Panel) -> Series:
    """Give the complete source breakdown on proposals of the required length."""
    yield (
        "depth",
        "scope",
        "writer",
        "draw",
        "criterion",
        "class",
        "n",
        "correct",
        "retained",
        "correct_retained",
        "given",
        "own_plus_given",
        "full_plus_given",
    )
    for scope, rows in p.main_screens():
        for (tag, writer), r in p.issued.items():
            full = real(r, rows)
            hit, keep = r.flags.take(2), r.flags.take(3)
            for k in CRITERIA:
                parts = membership(*(r.out.mask(k, t) for t in HALVES))
                for name, m in zip(MEMBERS, parts, strict=True):
                    selected = full & m
                    yield (
                        p.depth,
                        scope,
                        writer,
                        tag,
                        k,
                        name,
                        selected.bit_count(),
                        (hit & selected).bit_count(),
                        (keep & selected).bit_count(),
                        (selected & hit & keep).bit_count(),
                        *(
                            (r.out.mask(k, t) & selected).bit_count()
                            for t in ("h", tag + "+h", "full+h")
                        ),
                    )
