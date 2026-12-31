"""Inspect a single paragraph pair through several realignments without an index."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.encyclopedia import tokenize
from ai.training.descriptions.write.verify.positions import (
    Boundaries,
    Move,
    choose,
    contained,
)

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.descriptions.write.verify.positions import Words


@dataclass(slots=True)
class Track:
    """Annotate new positions so they can align later steps but cannot move again."""

    text: Words
    occupied: list[bool]

    def free(self, start: int, width: int) -> bool:
        """Test the whole proposed interval."""
        return not any(self.occupied[start : start + width])

    def replace(self, p: int, n: int, value: Words) -> None:
        """Move boundaries and prior marks with a change of width."""
        self.text = (*self.text[:p], *value, *self.text[p + n :])
        self.occupied[p : p + n] = [True] * len(value)


class State(NamedTuple):
    """Retain all three current rows for the example."""

    visible: Track
    prior: Track
    short: Track

    def steps(self, *, helper: bool) -> list[Move]:
        """Use a pair of flanks and determine whether all involved positions are free."""
        p, previous, d = self
        options = []
        for m in Boundaries(p.text).intervals(
            previous.text, previous.text if helper else d.text
        ):
            if not p.free(m.x, m.w) or not previous.free(m.y, m.v):
                continue
            if helper:
                if (
                    m.y != m.d
                    or m.left + m.right < 6
                    or contained(d.text, previous.text[m.y : m.y + m.v])
                ):
                    continue
            elif not d.free(m.d, m.v):
                continue
            options.append(m)
        return choose(sorted(options, key=Move.rank))

    def move(self, choices: list[Move], *, helper: bool) -> None:
        """Keep the coordinates relative to the beginning of this round."""
        p, previous, d = self
        if not helper:
            for m in reversed(choices):
                d.replace(m.d, m.v, p.text[m.x : m.x + m.w])
        for m in sorted(choices, key=lambda part: -part.y):
            words = p.text[m.x : m.x + m.w]
            previous.replace(m.y, m.v, words)
            p.replace(m.x, m.w, words)


class Stage(NamedTuple):
    """Display each transformation and the intermediate proposal."""

    role: str
    changes: tuple[tuple[Move, str, str], ...]
    paragraph: str
    description: str


def trace(p: str, previous: str, d: str, *, bridge: bool = False) -> Iterator[Stage]:
    """Use three tokenized strings and show each intermediate answer."""
    spellings: dict[str, int] = {}

    def track(row: str) -> Track:
        ids = tuple(
            spellings.setdefault(w, len(spellings) + 1) for w in row.casefold().split()
        )
        return Track(ids, [False] * len(ids))

    state = State(track(p), track(previous), track(d))
    words = ("", *spellings)

    def text(part: Words) -> str:
        return " ".join(words[i] for i in part)

    def step(kind: str) -> Stage:
        helper = kind == "helper"
        moves = state.steps(helper=helper)
        changes = tuple(
            (
                m,
                text(state.prior.text[m.y : m.y + m.v]),
                text(state.visible.text[m.x : m.x + m.w]),
            )
            for m in moves
        )
        state.move(moves, helper=helper)
        return Stage(kind, changes, text(state.prior.text), text(state.short.text))

    yield step("direct")
    if bridge:
        yield step("helper")
    while (more := step("again")).changes:
        yield more


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("visible")
    parser.add_argument("previous")
    parser.add_argument("short")
    parser.add_argument("--helper", action="store_true")
    args = parser.parse_args()
    for stage in trace(
        tokenize(args.visible),
        tokenize(args.previous),
        tokenize(args.short),
        bridge=args.helper,
    ):
        print(stage.role)
        for location, old, new in stage.changes:
            print(
                old,
                "→",
                new,
                "at paragraph",
                location.y,
                "and description",
                location.d if stage.role != "helper" else "unchanged",
                "with flanks",
                location.left,
                location.right,
            )
        print(stage.paragraph)
        print(stage.description)
