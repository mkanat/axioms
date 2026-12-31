"""Apply the fixed order of decisions to the same recorded or live proposals."""

from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from ai.training.revisions.spell.seams import Replies
    from ai.training.revisions.spell.spelling import Words


class Choice(NamedTuple):
    """Keep an ordinary alternative beside the proposed completion."""

    mechanism: str
    control: Words
    answer: Words


def boundary(copy: Words, channels: tuple[Replies | None, ...]) -> Choice:
    """Prefer immediate evidence from the last token, then an earlier witnessed move."""
    echo, follow, split, carry = channels
    control = carry["matched"] if carry else copy
    if split:
        return Choice("space in old word", split["mark"], split["once"])
    if follow:
        return Choice("next initial", control, follow["combined_run"])
    if echo and echo["strict"] != copy:
        return Choice("earlier change", control, echo["strict"])
    return Choice("literal alignment", control, control)


def partial(replies: Replies, join: Replies | None) -> Choice:
    """Use the two-word route when a letter appears in place of a space."""
    if join:
        return Choice("letter after old word", join["mark"], join["apply"])
    return Choice("partial word", replies["common"], replies["applied"])
