"""Use the aligned evidence or keep the longest literal Collection."""

from __future__ import annotations

import contextlib
from typing import TYPE_CHECKING

from ai.training.prose.opening.ledger import WRITTEN, Matrix, Text, decisions, numbers

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence
    from pathlib import Path

    from ai.training.prose.opening.ledger import Decision, Tokens

RULES = (
    "primary",
    "literal",
    "after",
    "shift",
    "all",
    "all_literal",
    "all_after",
    "longer",
    "return",
    "earlier",
    "column",
    "column_literal",
)
COLUMN = frozenset(("column", "column_literal"))


def alternatives(
    t: Decision,
    w: int,
    p: Sequence[int],
    training: Text,
    m: Matrix,
) -> Iterator[tuple[str, Tokens]]:
    """Render only from a visible opening, a literal width and training witnesses."""
    if (
        len(p) != t.cut
        or t.width + 5 > len(p)
        or w < 3
        or w > len(p)
        or t.length > len(p) - t.width
    ):
        raise ValueError("Inconsistent visible lengths")
    move = m.site(t.move.index)
    literal = m.site(t.literal.index)
    answer = move.answer(training, p, t.width)
    raw = literal.answer(training, p)
    after = literal.answer(training, p, t.width)
    if t.length > w or move.step < 6:
        yield "primary", answer
        yield "literal", raw
        yield "after", after
        yield "shift", move.answer(training, p[1:], t.width)
    yield "all", answer
    yield "all_literal", raw
    yield "all_after", after
    if t.length > w:
        yield "longer", answer
    if move.step < 6:
        yield "return", answer
    previous = m.site(t.earlier.index)
    if t.earlier.votes >= 2 and previous.step < 6:
        yield "earlier", previous.answer(training, p, t.width)
    by_column = m.site(t.step.index)
    if t.length > w or by_column.step < 6:
        yield "column", by_column.answer(training, p, t.width)
        yield "column_literal", m.site(t.column.index).answer(training, p)


def generate(
    source: Path, results: Path, dest: Path, split: str, *, scaled: bool
) -> None:
    """Encode only overrides relative to One, including unchanged decisions."""
    train = Text(source / "links" / "index")
    dev = Text(source / "prose" / split)
    one = numbers(source / "prose" / "literal" / f"{split}.one")
    matrix = Matrix(results)
    if (dev.starts[-1] - len(dev.starts) - 1) * 8 != len(one):
        raise ValueError("Incomplete literal decisions")
    suffix = "scaled.votes" if scaled else "votes"
    with contextlib.ExitStack() as stack:
        paths = {"primary": "scaled"} if scaled else {name: name for name in RULES}
        writers = {
            name: stack.enter_context((dest / f"{split}.{path}").open("wb"))
            for name, path in paths.items()
        }
        previous = -1
        for t in decisions(results / f"{split}.{suffix}"):
            if (
                t.number <= previous
                or t.number != dev.starts[t.row] + t.cut - 3 - t.row
            ):
                raise ValueError("Unsorted decisions or inconsistent address")
            previous = t.number
            prompt = dev.row(t.row, t.cut)
            for name, words in alternatives(
                t, one[t.number * 8], prompt, train, matrix
            ):
                if scaled and name != "primary":
                    break
                if len(words) < 6 and words[-1]:
                    raise ValueError("Short reply without End")
                writers[name].write(
                    WRITTEN.pack(t.number, *words, *([0] * (6 - len(words))))
                )
