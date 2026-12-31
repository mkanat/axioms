"""Adapters use the same training readers as the untouched-prompt experiments."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ai.training.inquiries.changes import rows
from ai.training.inquiries.move.live import Writer as Moving
from ai.training.inquiries.positions.live import Reader as Positions
from ai.training.inquiries.reciprocal.live import Reader as Reciprocal
from ai.training.inquiries.respond.live import Reader as Response
from ai.training.inquiries.silence.gates import Gate

if TYPE_CHECKING:
    from collections.abc import Callable
    from contextlib import ExitStack

    from ai.training.inquiries.data import Prompt, Words

METHODS = {
    "rows": rows.CHOICES,
    "positions": ("combined", "signed", "single", "reflected", "unsigned", "frequency"),
    "move": ("cross", "same", "flipped"),
    "respond": ("place", "single"),
    "reciprocal": ("original", "reciprocal"),
    "silence": ("conflict", "independent", "missing", "bag"),
}


def load(stack: ExitStack, group: str) -> Callable[[Prompt], dict[str, Words]]:
    """Load a fresh server. Never give it another prompt's output."""
    if group == "rows":
        return rows.predict
    if group == "positions":
        return stack.enter_context(Positions()).predict
    if group == "move":
        return stack.enter_context(Moving()).choices
    if group == "reciprocal":
        return stack.enter_context(Reciprocal()).predict
    if group == "respond":
        return Response().predict
    if group == "silence":
        reader = stack.enter_context(Positions())
        gate = Gate.fit()

        def silence(q: Prompt) -> dict[str, Words]:
            return gate.decide(q, reader.predict(q)["combined"])

        return silence
    raise ValueError(group)


def reader(stack: ExitStack, group: str) -> Callable[[Prompt], dict[str, Words]]:
    """Expose only the named primary procedures and fixed controls."""
    read = load(stack, group)

    def predict(q: Prompt) -> dict[str, Words]:
        all_choices = read(q)
        return {k: all_choices[k] for k in METHODS[group]}

    return predict
