"""Try each recurring order on your own words."""

from __future__ import annotations

import argparse

from ai.training.corpus.encyclopedia import tokenize
from ai.training.discover_movements.any.roles import crosses
from ai.training.discover_movements.any.transfer import Tables, lexical
from ai.training.discover_movements.mine import LEAST, MOST


def show(table: Tables, text: str, choice: str) -> None:
    """Print the chosen movement with its evidence and actual placement."""
    source = tuple(tokenize(text).casefold().split())
    print(" ".join(source))
    if not LEAST <= len(source) <= MOST:
        print(f"Expected {LEAST} to {MOST} tokens including punctuation")
        return
    options = [p for p in table.alternatives(source) if lexical(p.move)]
    kept = [p for p in options if not crosses(p)]
    if choice == "fixed" or (choice == "prefer" and kept):
        options = kept
    winner = Tables.best(options)
    if not winner:
        print("No eligible movement")
        return
    letter = chr(ord("A") + winner.blank)
    role = "crossing" if crosses(winner) else "fixed"
    print(winner.move.order.show())
    print(" | ".join(" ".join(w) for w in winner.move.pieces))
    print(
        f"{letter} ({role}) had {winner.total} occupants, {winner.same_width} at this width"
    )
    print(" ".join(winner.move.rows()[1]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--choice", choices=("any", "prefer", "fixed"), default="any")
    parser.add_argument("texts", nargs="+")
    args = parser.parse_args()
    program = Tables.prepare()
    for row in args.texts:
        show(program, row, args.choice)
