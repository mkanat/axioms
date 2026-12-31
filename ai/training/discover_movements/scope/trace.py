"""Trace the possible endings of a source while a second sentence is unfinished."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.discover_movements.scope.derive import Nested
from ai.training.discover_movements.write import edges

if TYPE_CHECKING:
    from ai.training.discover_movements.mine import Words


def trace(model: Nested, source: Words, prompt: Words) -> None:
    """Show the first proposal, possible independent movements and final transfer."""
    b = model.extra
    print("source", " ".join(source))
    print("prefix", " ".join(prompt))
    writer = model.writer
    chosen = writer.write(source, prompt)
    if not chosen:
        print("Opening rules out every unsplit proposal")
    else:
        print("initial", " ".join(chosen.rows()[1]))
        print("pieces", chosen.pieces)
        i = writer.order[0]
        mark = i, edges(chosen.pieces)[i]
        print("leading origin", mark, dict(writer.matrix.get(mark, {})))
    for p in model.options(source, prompt):
        t = p.tail
        print(
            " ".join(t),
            "full",
            b.full[t],
            "first",
            b.head[(t[0], len(t))],
            "last",
            b.raw_last[(t[-1], len(t))],
            "start",
            b.start[t],
            "proposal",
            " ".join(p.answer),
        )
    result = model.write(source, prompt)
    for method in ("combined", "start", "simple", "cross"):
        print(method, " ".join(result[method]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prefix")
    parser.add_argument("sources", nargs="+")
    args = parser.parse_args()
    rows = [tuple(line.casefold().split()) for line in args.sources]
    program = Nested.collect(rows)
    for request in rows:
        trace(program, request, tuple(args.prefix.casefold().split()))
