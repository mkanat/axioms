"""Complete a target prefix given a previous version of the same paragraph."""

from __future__ import annotations

import argparse
from io import StringIO
from typing import TYPE_CHECKING

from ai.training.revisions.spell import displacement, panels, policy
from ai.training.revisions.spell.answer import Reader
from ai.training.revisions.spell.prepare import BASE
from ai.training.revisions.spell.produce import Books, Writer

if TYPE_CHECKING:
    from ai.training.revisions.spell.spelling import Words


def ask(data: Reader, old: Words, prefix: Words, typed: str = "") -> policy.Choice:
    """Open no evaluation source. Only the supplied prefix defines the current cut."""
    if (
        not old
        or any(w.split() != [w] for w in (*old, *prefix))
        or (typed and typed.split() != [typed])
    ):
        raise ValueError("Use individual nonempty tokens and one older paragraph")
    books = [StringIO() for _ in Books._fields]
    writer = Writer(data, Books(*books))
    current = (*prefix, typed) if typed else prefix
    coded = writer.paragraph(0, old, current)
    row = panels.Row(0, 0, 0, 0, 0, old, current, memoryview(coded))
    final = len(prefix)
    active = {}
    for name, stream in zip(Books._fields, books, strict=True):
        for line in stream.getvalue().splitlines():
            _, j, i, *fields = line.split("\t")
            if int(j) == final:
                active[name] = panels.Cut(row, final, int(i), fields)
    if typed:
        if "partial" not in active:
            raise ValueError(
                "Type through the first differing character at an anchored alphabetic opening"
            )
        split = (
            displacement.answers(active["join"], split=False)
            if "join" in active
            else None
        )
        return policy.partial(panels.partial(active["partial"]), split)
    return policy.boundary(
        row.copy(final),
        (
            panels.boundary(active["boundary"]) if "boundary" in active else None,
            panels.initial(active["initial"], data.initials.alphabet)
            if "initial" in active
            else None,
            displacement.answers(active["split"], split=True)
            if "split" in active
            else None,
            panels.carry(active["carry"]) if "carry" in active else None,
        ),
    )


def display(reply: Words) -> str:
    """Show an actual End separately from the absence of an answer."""
    return " ".join(w or "<end>" for w in reply) if reply else "<abstain>"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("old", help="Prior paragraph with spaces between tokens")
    parser.add_argument(
        "seen", help="Current paragraph through its last complete token"
    )
    parser.add_argument(
        "--typed", default="", help="Next word through the first differing character"
    )
    parser.add_argument("--tables", choices=tuple(BASE), default="train")
    args = parser.parse_args()
    result = ask(
        Reader(BASE[args.tables]),
        tuple(args.old.split()),
        tuple(args.seen.split()),
        args.typed,
    )
    print("Basis       ", result.mechanism)
    print("Control     ", display(result.control))
    print("Proposed    ", display(result.answer))
