"""Follow answers back into new questions until End or a fixed horizon."""

from __future__ import annotations

from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.inquiries.reciprocal.ask import LIMIT, RULES

if TYPE_CHECKING:
    from ai.training.inquiries.data import Words
    from ai.training.inquiries.reciprocal.ask import Questioner
    from ai.training.inquiries.reciprocal.axis import Origin


class Draft(NamedTuple):
    """Words after the cut and the reason for the last decision."""

    words: Words
    stop: str


def complete(
    r: Questioner,
    a: Origin,
    q: Words,
    methods: tuple[str, ...] = RULES,
    limit: int = LIMIT,
) -> dict[str, Draft]:
    """Reopen on the actual continuation, sharing work only on identical prefixes."""
    if (
        limit <= 0
        or not methods
        or not set(methods) <= set(RULES)
        or len(set(methods)) != len(methods)
    ):
        raise ValueError("Invalid writing trial")
    active: dict[Words, list[str]] = {(): list(methods)}
    done: dict[str, Draft] = {}
    while active:
        next_step: dict[Words, list[str]] = defaultdict(list)
        for words, rules in active.items():
            offers = r.ask(a, q + words)
            for name in rules:
                x = offers[name]
                if x is None:
                    done[name] = Draft(words, "abstain")
                elif not x:
                    done[name] = Draft(words, "End")
                elif len(words) + 1 == limit:
                    done[name] = Draft((*words, x), "limit")
                else:
                    next_step[(*words, x)].append(name)
        active = next_step
    if set(done) != set(methods):
        raise ValueError("Incomplete trial")
    return done
