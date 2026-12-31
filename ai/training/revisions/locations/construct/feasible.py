"""Check exactly which references could be written on at least one complete path."""

from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

from ai.training.revisions.locations.construct.paths import levels

if TYPE_CHECKING:
    from ai.training.revisions.locations.construct.paths import Pair, Text
    from ai.training.revisions.locations.construct.write import Forecast

type State = dict[tuple[Pair, int], int]
ALL = 1
FLEXIBLE = 2


class Feasibility(NamedTuple):
    """Distinguish a reachable count from reachable wording."""

    required: bool
    optional: bool


def advance(
    previous: State,
    text: tuple[Text, Text, Text],
    layer: tuple[Pair, ...],
) -> State:
    """Extend an exact reference prefix by a mandatory or optional local insertion."""
    result: State = {}
    x, y, reference = text
    for i, j in layer:
        for ((a, b), p), modes in previous.items():
            if i <= a or j <= b:
                continue
            words = y[b + 1 : j + 1]
            span = x[a + 1 : i] if j == b + 1 else ()
            full = span + words
            q = p + len(full)
            if reference[p:q] == full:
                state = ((i, j), q)
                result[state] = result.get(state, 0) | modes
            q = p + len(words)
            if span and modes & FLEXIBLE and reference[p:q] == words:
                state = ((i, j), q)
                result[state] = result.get(state, 0) | FLEXIBLE
    return result


def possible(x: Text, y: Text, reference: Text) -> Feasibility:
    """Ask whether a single path could reach the entire reference, including End."""
    current: State = {((-1, -1), 0): ALL | FLEXIBLE}
    end = len(x), len(y)
    for layer in (*levels(x, y), (end,)):
        current = advance(current, (x, y, reference), layer)
        if not current:
            break
    reached = current.get((end, len(reference)), 0)
    return Feasibility(bool(reached & ALL), bool(reached & FLEXIBLE))


def reachable(
    x: Text, y: Text, reference: Text, support: Forecast, *, exact: bool
) -> Feasibility:
    """Use simple witnesses before searching, then check the saved count sets."""
    need = len(reference) - len(y)
    if exact:
        result = Feasibility(required=True, optional=True)
    elif need not in support.optional:
        result = Feasibility(required=False, optional=False)
    elif not need:
        result = Feasibility(required=0 in support.required, optional=True)
    else:
        result = possible(x, y, reference)
    if result.required and not result.optional:
        raise ValueError("Requiring all spans is a permitted optional choice")
    if (result.required and need not in support.required) or (
        result.optional and need not in support.optional
    ):
        raise ValueError("Reachable path with unsupported count")
    return result
