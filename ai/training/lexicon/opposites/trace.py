"""Query the sealed study with case-insensitive space-separated tokens."""

from __future__ import annotations

import argparse
from bisect import bisect_right
from typing import TYPE_CHECKING

from ai.training.bridges.tables import PG
from ai.training.lexicon.opposites.continue_pairs import patterns
from ai.training.lexicon.opposites.derive import numbers
from ai.training.lexicon.opposites.exclude import vocabulary
from ai.training.lexicon.opposites.screen import OUT

if TYPE_CHECKING:
    from collections.abc import Sequence

    from ai.training.lexicon.opposites.continue_pairs import Pattern


def compare(x: str, choices: list[str]) -> None:
    """Locate the evidence and the first marked book for every requested exchange."""
    names = {(min(x, y), max(x, y)): y for y in choices}
    pairs = {}
    with (OUT / "evidence").open() as f:
        keys = next(f).split()
        for line in f:
            _, a, b, *_ = line.split(maxsplit=3)
            if (a, b) in names:
                pairs[names[(a, b)]] = dict(zip(keys, line.split(), strict=True))
    with (PG / "books.tsv").open() as src:
        books = [t.split()[1] for t in src if t.startswith("train\t")]
    starts = numbers(OUT / "starts")
    fields = ("slots", "all_books", "inside_books", "joint_books", "mixed")
    print("x y", *fields, "first_book position")
    for y in choices:
        if not (d := pairs.get(y)):
            print(x, y, "outside exchange inventory")
            continue
        position = int(d["initial"])
        book = books[bisect_right(starts, position) - 1] if position else "-"
        print(x, y, *(d[k] for k in fields), book, position)


def opening(
    row: list[str], words: Sequence[str], signs: list[Pattern]
) -> tuple[int, str] | None:
    """Match an entire suffix, preferring the longest earlier origin."""
    for p in sorted(signs, key=lambda z: -len(z.before)):
        j = len(row) - len(p.after) - 1
        k = j - len(p.before)
        if (
            k >= 0
            and row[k:j] == [words[i] for i in p.before]
            and row[j + 1 :] == [words[i] for i in p.after]
        ):
            return p.q, row[j]
    return None


def complete(tokens: list[str]) -> None:
    """Find previously issued replies, including two-word completions where available."""
    with (PG / "index/words").open() as src:
        words = [line.removesuffix("\n") for line in src]
    words[0] = "(End)"
    names = vocabulary()
    query = opening(tokens, words, patterns())
    if not query or query[1] not in names:
        print("No covered opening")
        return
    channel, x = query
    code = names[x].code
    print("marker", channel // 2, "origin", x)
    for table, start in (("choices", 5), ("double", 4)):
        with (OUT / table).open() as f:
            labels = next(f).split()
            for line in f:
                if not line.startswith(f"{channel} {code} "):
                    continue
                print(table)
                for j, (label, r) in enumerate(zip(labels, line.split(), strict=True)):
                    if j >= start:
                        print(label, *(words[int(i)] for i in r.split(",")))
                    elif j >= 2:
                        print(label, r)
                break


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["compare", "complete"])
    parser.add_argument("words", nargs="+")
    args = parser.parse_args()
    raw: list[str] = args.words
    prompt = " ".join(raw).casefold().split()
    if not prompt:
        parser.error("Empty input")
    if args.mode == "compare":
        if len(prompt) < 2:
            parser.error("Supply an origin and at least one possible partner")
        compare(prompt[0], prompt[1:])
    else:
        complete(prompt)
