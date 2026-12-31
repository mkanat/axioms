"""Use the proposed return only when two sites support the whole continuation."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ai.training.recurrence.ledger import Seq, Vote


def use(vote: Vote) -> bool:
    """Choose a shared proposal containing X."""
    return vote.step < 6 and vote.count >= 2


def prefer(vote: Vote, move: Seq, suffix: Seq) -> Seq:
    """Start with the literal suffix and optionally replace all six positions."""
    return move if use(vote) else suffix


def alternatives(
    vote: Vote,
    move: Seq,
    suffix: Seq,
    shared: int,
    ordinary: tuple[int, int],
) -> dict[str, Seq]:
    """Compare the primary decision with more and less restrictive alternatives."""
    majority = vote.count * 2 > shared
    support, sites = ordinary
    strong = vote.count * sites > support * shared
    return {
        "any": move if vote.step < 6 else suffix,
        "prefer": prefer(vote, move, suffix),
        "untied": move if use(vote) and not vote.tied else suffix,
        "majority": move if vote.step < 6 and majority else suffix,
        "share": move if use(vote) and strong else suffix,
    }
