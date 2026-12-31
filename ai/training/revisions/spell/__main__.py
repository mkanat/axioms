"""Try the learned initial-letter movements using just the small published tables."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.revisions.spell.answer import request
from ai.training.revisions.spell.demo import display
from ai.training.revisions.spell.initials import Initials
from ai.training.revisions.spell.prefix import Cursor, emit

if TYPE_CHECKING:
    from ai.training.revisions.spell.spelling import Words

DATA = Path(__file__).with_name("results") / "letters"


def suggest(
    tables: Initials, old: Words, seen: Words, typed: str = ""
) -> dict[str, Words]:
    """Use word-initial position for runs and a character vote inside one word."""
    c = Cursor(old)
    last = None
    for word in seen:
        last = tables.after(c, word)
        c.append(word)
    if typed:
        if request(c, typed) != typed or typed.split() != [typed]:
            raise ValueError("Supply the word only through its first differing letter")
        i = c.site.pos
        words = tables.within(c.old[i], typed)
        if not words:
            raise ValueError("No learned letter pair at the supplied position")
        return {
            "One change": emit(old, i, 1, words["single"]),
            "From characters": emit(old, i, 1, words["inward"]),
            "From words": emit(old, i, 1, words["outward"]),
        }
    if not last:
        raise ValueError("End the visible prefix immediately after an initial exchange")
    copy = emit(old, last.pos)
    length = last.runs["start"]
    moved = tuple(tables.alphabet.exchange(w) for w in copy[:length])
    return {
        "Realign": copy,
        "From Start": moved + copy[length:],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("old", help="Prior paragraph with spaces between tokens")
    parser.add_argument("seen", help="Current prefix through its last complete word")
    parser.add_argument(
        "--typed", default="", help="Next word through its first differing letter"
    )
    args = parser.parse_args()
    guesses = suggest(
        Initials(DATA), tuple(args.old.split()), tuple(args.seen.split()), args.typed
    )
    for label, completion in guesses.items():
        print(f"{label:<16}", display(completion))
