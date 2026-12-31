"""Write from the opening, deciding each time how many proposed positions to keep."""

from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from ai.training.prose.live.engine import Reader
    from ai.training.prose.live.names import Words

POLICIES = (
    "first_column",
    "first_whole",
    "shared_column",
    "shared_whole",
    "once",
    "end",
)


class Action(NamedTuple):
    """Append the accepted part now. A pending piece may still be interrupted by End."""

    take: Words
    pending: Words = ()


def choose(
    policy: str, whole: Words, column: Words, pending: Words, *, first: bool
) -> Action:
    """Compare actual proposals without a continuation, remaining length or scores."""
    if policy == "once":
        return Action(column[:1] if first else whole)
    if policy == "end":
        proposal = pending
        if not pending or (whole and bool(pending[0]) != bool(whole[0])):
            proposal = whole
        return Action(proposal[:1], proposal[1:])
    if policy not in POLICIES:
        raise ValueError(f"Unknown commitment rule {policy}")
    if whole[:1] != column[:1]:
        return Action((column if policy.endswith("_column") else whole)[:1])
    if policy.startswith("first"):
        return Action(whole)
    i = 0
    for x, y in zip(whole, column, strict=False):
        if x != y:
            break
        i += 1
    return Action(whole[:i])


class Draft(NamedTuple):
    """Record a free continuation. A final zero indicates an explicit End."""

    words: Words
    stop: str
    actions: list[Words]


def write(
    reader: Reader,
    prompt: Words,
    route: str = "combined_first_column",
    *,
    earlier: tuple[Words, ...] = (),
    limit: int = 24,
) -> Draft:
    """Take successive shared or single decisions with the ordinary free writer."""
    if limit < 1:
        raise ValueError("Use a positive length")
    writer, policy = route.split("_", 1)
    if writer not in {"combined", "corroborate"}:
        raise ValueError("Choose a combined or corroborate writer")
    made: Words = ()
    pending: Words = ()
    actions: list[Words] = []
    while len(made) < limit:
        evidence = reader.inspect(prompt + made)
        whole = reader.decide(evidence, writer, earlier).reply
        column = (
            ()
            if policy == "end"
            else reader.decide(evidence, writer + "_col", earlier).reply
        )
        take, pending = choose(policy, whole, column, pending, first=not made)
        actions.append(take)
        if not take:
            return Draft(made, "abstain", actions)
        made += take[: limit - len(made)]
        if made[-1] == 0:
            return Draft(made, "End", actions)
    return Draft(made, "limit", actions)
