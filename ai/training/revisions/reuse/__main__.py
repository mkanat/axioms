"""Try applying an earlier change to a paragraph of your own."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.corpus.encyclopedia import tokenize
from ai.training.revisions.reuse.background import Others, key
from ai.training.revisions.reuse.exchange import Passage, columns, tokens
from ai.training.revisions.reuse.rules import common, draft, letters
from ai.training.revisions.reuse.writer import History, rewrite

if TYPE_CHECKING:
    from ai.training.revisions.reuse.exchange import Words


def words(text: str) -> Words:
    """Apply the same tokenization as to the two printed versions."""
    return tokens(tokenize(text))


def show(h: History, old: Words, rule: str) -> None:
    """Print the proposed paragraph, then explain where the evidence came from."""
    answer = draft(h, old, Others(None))
    if not answer.offers:
        print(key(old))
        print("  No previous changed interval recurs.")
        return
    changes = answer.assignments[rule]
    print(key(rewrite(old, answer.offers, changes)))
    for a, proposed in zip(answer.offers, changes, strict=True):
        prev = h.old.rows[a.donor]
        newer = h.new.rows[a.donor]
        left = columns(prev, a.donor_i, len(a.x))
        right = columns(newer, a.donor_j, len(a.y))
        earlier = left.same(right)
        here = columns(old, a.i, len(a.x))
        occupied = [
            (sign * i, w)
            for sign, u, v in zip((-1, 1), here, earlier, strict=True)
            for i, (w, t) in enumerate(zip(u, v, strict=False), start=1)
            if w == t
        ]
        positions = " ".join(f"{i:+d}={w}" for i, w in sorted(occupied))
        x, y = letters(a.x), letters(a.y)
        print(
            f"  At position {a.i}, {key(a.x)!r} → {key(a.y)!r}. Wrote {key(proposed)!r}."
        )
        print(
            f"  Pair {a.donor + 1}, {a.best.same} common columns",
            positions.replace("\0", "Start").replace("\1", "End"),
        )
        print(
            f"  Matching characters {common(x, y)}/{max(len(x), len(y))}. Exclusive {a.exclusive}."
        )
        print(
            f"  Prior changes {a.votes}. Position comparison {a.observed} - {a.opposed} = {a.contrast.same}."
        )


def main() -> None:
    """Supply any number of changed or unchanged observations in article order."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--pair", nargs=2, action="append", required=True, metavar=("OLD", "NEW")
    )
    parser.add_argument(
        "--rule",
        default="signed",
        choices=("signed", "all", "repeated", "extend", "union", "again"),
    )
    parser.add_argument("paragraphs", nargs="+")
    args = parser.parse_args()
    h = History()
    for a, b in args.pair:
        h.learn(Passage(words(a), words(b)))
    for s in args.paragraphs:
        show(h, words(s), args.rule)


if __name__ == "__main__":
    main()
