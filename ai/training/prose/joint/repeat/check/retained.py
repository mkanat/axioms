"""Determine which repeated-origin witnesses are forced by the initial ballot."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.joint.gap.check.replay import LONGEST, PILOT, affordable
from ai.training.prose.joint.recur.check.reader import Archive, confirmed, openings

from .reader import across, bound_length, groups, project
from .replay import Opening, inserted, rebuild

if TYPE_CHECKING:
    from ai.training.prose.joint.exchange.check.votes import Record
    from ai.training.prose.joint.gap.check.replay import Site, Words

    from .replay import Row


class Shift(NamedTuple):
    """The initial winner and its locations in the shifted question."""

    old: Record
    j: int
    row: Row

    @property
    def endpoint(self) -> int:
        """The original physical witness at the new position."""
        return self.old.site + self.j

    @property
    def width(self) -> int:
        """The original aligned width including the inserted positions."""
        return self.old.length + self.j

    @property
    def interval(self) -> Words:
        """The shifted opening through the return of X."""
        return self.row.opening.q[-self.width :]


def retained(
    source: Archive, shift: Shift, prior: list[Site], tally: Counter[str]
) -> set[int]:
    """Project original witnesses to the return position from their own replies."""
    old, j = shift.old, shift.j
    if len(prior) != old.n or any(s.length != old.length for s in prior):
        raise ValueError("Inconsistent original electorate")
    exact = shift.interval.count(old.x) == 2
    tally["two_x"] += exact
    tally["old_sites"] += len(prior)
    expected: set[int] = set()
    if exact:
        for site in prior:
            if site.distance != old.d:
                continue
            y = source.text[site.p + 1 - site.distance]
            required = (*shift.interval[-j:-1], y)
            if y not in shift.interval and source.reply(site.p)[:j] == required:
                expected.add(site.p + j)
    if (shift.endpoint in expected) != (exact and old.y not in shift.interval):
        raise ValueError("First marked return differs from the donor")
    tally["old_shifted"] += len(expected)
    tally["old_primary_possible"] += shift.endpoint in expected
    return expected


def repeated(
    source: Archive, shift: Shift, prior: list[Site], tally: Counter[str]
) -> None:
    """Compare physical addresses at the old width and at the maximal new width."""
    q, h, x = shift.row.opening.q, shift.width, shift.old.x
    choice = shift.row.comparison
    projected = project(source, q, shift.row.one.length)
    match = groups(source, q, projected)
    old = retained(source, shift, prior, tally)
    m = projected.minimum
    eligible = 0 < m <= h
    tally["minimum_above"] += m > h
    tally["minimum_missing"] += not m
    tally["origin_beyond_limit"] += not m and shift.old.d + shift.j > LONGEST
    tally["minimum_permits"] += eligible
    if shift.interval.count(x) == 2:
        reached = {p for p in projected.ends if bound_length(source, q, m, p) >= h}
        if not reached <= old or (eligible and old != reached):
            raise ValueError("Wrong set of shifted witnesses")
        if match.length > h and (
            q[-h - 1] != x
            or any(source.text[p - h] != source.text[p] for p in match.bound)
        ):
            raise ValueError("Longer extension would contradict earlier maximality")
        tally["compared"] += eligible
        tally["old_at_width"] += len(reached)
    if eligible and old and match.length < h:
        raise ValueError("Dropped a legal repeated placement")
    if match.length:
        tally["linked"] += 1
        tally["longer"] += match.length > h
        tally["shorter"] += match.length < h
        tally["same_width"] += match.length == h
        original = {s.p + shift.j for s in prior if source.reply(s.p)[shift.j - 1]}
        tally["all_old"] += all(p in original for p in match.bound)
        tally["new_at_width"] += match.length >= h and any(
            p not in original for p in match.bound
        )
        tally["primary_survives"] += shift.endpoint in match.bound
        tally["winner_survives"] += shift.endpoint == choice.bound.whole
        tally["all_retained_sites"] += len(match.bound)
        tally["old_retained_sites"] += sum(p in original for p in match.bound)
        tally["linked_varied"] += choice.pages and choice.varied
        tally["retained_varied"] += all(across(source, tuple(sorted(old))))
    else:
        tally["absent"] += 1


def last(source: Archive, shift: Shift, tally: Counter[str]) -> None:
    """Check that a final change alone encounters the old disagreement at d+j."""
    q, p = shift.row.opening.q, shift.endpoint
    width = shift.old.d + shift.j - 1
    minimum, _ = affordable(source, q, shift.row.one.length)
    sites = [s for s in source.align(q, minimum) if s.distance == 1]
    retained_lengths = [s.length for s in sites if s.p == p]
    legal = 0 < minimum <= width
    if retained_lengths != ([width] if legal else []):
        raise ValueError("Unexpected last-free donor depth")
    last_vote = shift.row.final
    tally["last_eligible"] += legal
    tally["last_survives"] += legal and last_vote.length == width
    tally["last_winner"] += last_vote.whole == p
    tally["last_longer"] += legal and last_vote.length > width


def remaining(source: Archive, shift: Shift, tally: Counter[str]) -> None:
    """When a physical donor persists, later marks explain all residual changes."""
    p = shift.row.comparison.bound.whole
    if not p or shift.j == 6:
        return
    width = 6 - shift.j
    fresh = source.reply(p)[:width]
    initial = shift.old.response(source)[shift.j :]
    tally["remaining"] += 1
    tally["remaining_changes"] += fresh != initial
    if p == shift.endpoint:
        changed = bool(shift.old.mask >> shift.j)
        tally["remaining_same_source"] += 1
        tally["remaining_later_marks"] += changed
        if source.reply(shift.old.site)[shift.j :] != fresh or changed != (
            initial != fresh
        ):
            raise ValueError("Unexpected difference after shifting one donor")


def audit(source: Archive, prompt: Words, tally: Counter[str]) -> None:
    """Reread the visible prefix, append the first return and test its origins."""
    source.cache.clear()
    reading = source.ask(prompt)
    old = reading.whole
    if old is None or not confirmed(old):
        raise ValueError("Missing confirmed marked offer")
    original = Opening(0, 0, 0, prompt)
    included = inserted(source, original, old, tally)
    old_sites = source.placements(prompt, reading.one.length)
    new, _ = rebuild(source, included, source.literal_ballot(included.q))
    shift = Shift(old, included.extra, new)
    repeated(source, shift, old_sites, tally)
    last(source, shift, tally)
    remaining(source, shift, tally)


def run() -> None:
    """Recover the earliest confirmed whole transfers on pilot articles."""
    source = Archive(PILOT)
    tally: Counter[str] = Counter()
    for origin in openings(source, PILOT):
        if origin.flags & 2:
            audit(source, origin.prompt, tally)
    for key, n in sorted(tally.items()):
        print(key, n)


if __name__ == "__main__":
    run()
