"""Move the origin to the new word, then look for a recurring position for a name."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.corpus.articles.lookup import Articles
from ai.training.paragraph_facts.learn import (
    OUT,
    SPAN,
    STOP,
    Positions,
    first_two,
    masked,
    read,
    sample,
)

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence
    from pathlib import Path

type Role = tuple[int, int]
REACH = 24


def starts_name(word: str) -> bool:
    """Treat an uppercase initial as a possible start of a name."""
    return word[0].isupper()


def continuations(words: list[str], pos: int) -> Iterator[str]:
    """Observe lower-case spellings at the left edge of an uppercase Collection."""
    for i in range(pos + 2, min(len(words), pos + REACH + 1)):
        before = words[i - 1]
        if before in STOP or words[i] in STOP:
            break
        if starts_name(words[i]) and before.isalpha() and before.islower():
            yield before


def near(words: list[str], pos: int) -> Iterator[str]:
    """Inspect a Mass on either side of an occurrence of the new origin."""
    for sign in (-1, 1):
        for k in range(1, SPAN + 1):
            j = pos + sign * k
            if not 0 <= j < len(words) or words[j] in STOP:
                break
            if words[j].isdecimal():
                yield words[j]


def observations(rows: Sequence[str], positions: Positions) -> dict[Role, set[str]]:
    """Count each offered left neighbor once per training document and role."""
    cues: dict[str, dict[str, Role]] = defaultdict(dict)
    for width, pair in first_two(rows[0]).items():
        if len(pair) == 2:
            for side, word in enumerate(pair):
                tag = width, side
                if tag in positions.origins:
                    cues[positions.origins[tag].cue][word] = tag
    result: dict[Role, set[str]] = defaultdict(set)
    if not cues:
        return result
    for row in rows[1:]:
        words = row.split()
        if len(words) < 5:
            continue
        for pos, word in enumerate(words):
            possible = cues.get(word.casefold())
            if possible:
                for year in near(words, pos):
                    if year in possible:
                        result[possible[year]].update(continuations(words, pos))
    return result


def path(stride: int) -> Path:
    """Locate the additional observed positions."""
    return OUT / f"placements-{stride}.tsv"


def train(stride: int) -> None:
    """Find the most frequent neighbor for each discovered role."""
    pos = Positions(read(stride, "long"), more=True)
    offers: dict[Role, Counter[str]] = defaultdict(Counter)
    for rows in sample(Articles("train"), masked(), stride):
        for tag, new in observations(rows, pos).items():
            offers[tag].update(new)
    with path(stride).open("w", encoding="utf-8") as stream:
        for tag, counts in sorted(offers.items()):
            ranking = sorted(counts.items(), key=lambda p: (-p[1], p[0]))
            print(tag, pos.origins[tag].cue, ranking[:8])
            for w, c in ranking:
                print(*tag, w, c, sep="\t", file=stream)


def headings(stride: int) -> dict[Role, str]:
    """Read one observed predecessor per type of position."""
    result: dict[Role, str] = {}
    with path(stride).open(encoding="utf-8") as stream:
        for line in stream:
            size, side, word, _ = line.split()
            result.setdefault((int(size), int(side)), word)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stride", type=int, default=8)
    train(parser.parse_args().stride)
