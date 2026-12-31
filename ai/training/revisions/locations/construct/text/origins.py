"""Compare complete words between the pairs retained by every greatest alignment."""

from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

from ai.training.revisions.locations.construct import paths, write

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.revisions.locations.construct.paths import Levels, Pair, Text
    from ai.training.revisions.locations.construct.write import Action, Forecast


class State(NamedTuple):
    """At a single pair, retain the spelling if every incoming prefix agrees."""

    least: int
    most: int
    words: Text | None

    def append(self, extra: Text, visible: Text) -> State:
        """Later visible words are always retained, including skipped positions."""
        words = None if self.words is None else self.words + extra + visible
        return State(self.least + len(extra), self.most + len(extra), words)

    def merge(self, other: State) -> State:
        """Different prefixes at one pair admit a common suffix, preserving disagreement."""
        return State(
            min(self.least, other.least),
            max(self.most, other.most),
            self.words if self.words == other.words else None,
        )


def advance(x: Text, y: Text, endpoint: Pair, previous: dict[Pair, State]) -> State:
    """Collect every compatible predecessor for a single position pair."""
    i, j = endpoint
    result = None
    for (a, b), state in previous.items():
        if a >= i or b >= j:
            continue
        extra = x[a + 1 : i] if j == b + 1 else ()
        new = state.append(extra, y[b + 1 : j + 1])
        result = new if result is None else result.merge(new)
    if result is None:
        raise ValueError("A retained pair has no predecessor")
    return result


def between(x: Text, y: Text, start: Pair, layers: Levels) -> State:
    """Close one interval at its single fixed origin, included when visible."""
    previous = {start: State(0, 0, ())}
    for level in layers:
        previous = {point: advance(x, y, point, previous) for point in level}
    (single,) = previous.values()
    return single


def surface(y: Text, actions: Action, left: int, right: int) -> Text:
    """Render exactly the specified interval, including the right fixed origin."""
    part = tuple((g - left, words) for g, words in actions if left <= g <= right)
    return write.construct(y[left : right + 1], part)


class Window(NamedTuple):
    """Flags apply to every gap in the inclusive range, including either edge."""

    left: int
    right: int
    text: bool
    count: bool
    embedded: bool
    ends: bool


def window(
    x: Text, y: Text, start: Pair, layers: Levels, choices: dict[str, Action]
) -> tuple[Window, State]:
    """Compare local positions, number, both extreme paths and all completed words."""
    left, right = start[1] + 1, layers[-1][0][1]
    result = between(x, y, start, layers)
    a = surface(y, choices["primary"], left, right)
    b = surface(y, choices["latest"], left, right)
    count = result.least == result.most
    embedded = right - left == len(layers) - 1
    text = result.words is not None
    if embedded and not text:
        raise ValueError("Different reconstructions despite full visible embedding")
    if text and (not count or a != b or a != result.words):
        raise ValueError("Complete agreement incompatible with recorded proposals")
    return Window(left, right, text, count, embedded, a == b), result


def fixed(layers: Levels, end: Pair) -> Iterator[tuple[Pair, Levels]]:
    """Split at layers with only one possible pair, hence fixed for every path."""
    origin = (-1, -1)
    first = 0
    complete = (*layers, (end,))
    for i, layer in enumerate(complete):
        if len(layer) == 1:
            yield origin, complete[first : i + 1]
            origin = layer[0]
            first = i + 1


def analyze(x: Text, y: Text, reply: Forecast) -> tuple[Window, ...]:
    """Evaluate ambiguous intervals only and verify all count bounds."""
    choices = reply.choices()
    levels = paths.levels(x, y)
    first, last = paths.extremes(levels, len(x), len(y))
    if (
        write.transfer(x, y, first) != choices["primary"]
        or write.transfer(x, y, last) != choices["latest"]
    ):
        raise ValueError("Different primary or reverse reading of the input")
    least = most = 0
    result = []
    for start, layers in fixed(levels, (len(x), len(y))):
        if len(layers) == 1:
            i, j = layers[0][0]
            if j == start[1] + 1:
                least += i - start[0] - 1
                most += i - start[0] - 1
            continue
        decision, state = window(x, y, start, layers, choices)
        result.append(decision)
        least += state.least
        most += state.most
    if (least, most) != (reply.required[0], reply.required[-1]):
        raise ValueError("Inconsistent global range of supported insertion counts")
    return tuple(result)
