"""Separate passage views and continuation offers before reading book positions."""

from __future__ import annotations

from array import array
from itertools import batched
from typing import TYPE_CHECKING, NamedTuple

from ai.training.lexicon.examples.draw import OUT, RADIUS
from ai.training.lexicon.observations.senses.screen import ids

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path


MINIMUM = 1_000
LIMIT = 1_000_000
FULL = tuple(i for i in range(-RADIUS, RADIUS + 1) if i)
LEFT = tuple(range(1 - RADIUS, 0))


class Window(NamedTuple):
    """The central word, then positions in FULL. The empty string indicates a boundary."""

    center: str
    terms: tuple[str, ...]


def windows(path: Path) -> Iterator[Window]:
    """Respect original token positions. Punctuation, though ineligible, takes space."""
    with path.open(encoding="utf-8") as f:
        for i, line in enumerate(f, 1):
            key, raw, text = line.split("\t")
            words = text.casefold().split()
            at = int(raw)
            if i != int(key) or not 0 <= at < len(words) or not words[at].isalpha():
                raise ValueError("Wrong line number or central token")
            yield Window(
                words[at],
                tuple(words[at + k] if 0 <= at + k < len(words) else "" for k in FULL),
            )


def continuation(rows: tuple[Window, ...]) -> tuple[str, str, int] | None:
    """Offer the two next words alphabetically. Withhold which goes first."""
    a, b = (r.terms[FULL.index(1)] for r in rows[2:])
    if not (a.isalpha() and b.isalpha() and a != b):
        return None
    return min(a, b), max(a, b), int(a > b)


def split(work: Path) -> tuple[set[int], set[int]]:
    """Write fixed-width signed positions and a separate strict prefixes-only view."""
    path = work / "contexts.tsv"
    visible = {term for row in windows(path) for term in (row.center, *row.terms)}
    code = ids(visible)
    if code.get("", 0) != 0:
        raise ValueError("Index boundary changed")
    words = {code[w] for w in visible if w.isalpha()}
    offers: set[int] = set()
    with (
        (work / "full.tsv").open("w", encoding="ascii") as full,
        (work / "prefix.tsv").open("w", encoding="ascii") as prefix,
        (work / "offers.tsv").open("w", encoding="ascii") as answers,
    ):
        for n, rows in enumerate(batched(windows(path), 4), 1):
            if len(rows) != 4 or len({r.center for r in rows}) != 1:
                raise ValueError("Expected four uses of the same spelling")
            x = code[rows[0].center]
            print(n, x, *(code[w] for r in rows for w in r.terms), sep="\t", file=full)
            if pair := continuation(rows):
                a, b, answer = pair
                offers.update((code[a], code[b]))
                print(
                    n,
                    x,
                    code[a],
                    code[b],
                    *(code[r.terms[FULL.index(k)]] for r in rows for k in LEFT),
                    sep="\t",
                    file=prefix,
                )
                print(n, answer, sep="\t", file=answers)
    return words, offers


def store(path: Path, codes: list[int]) -> None:
    """Keep the exact ID order of each dimension."""
    path.write_text("".join(f"{k}\n" for k in codes), encoding="ascii")


def prepare(work: Path) -> None:
    """Choose candidate and cue vocabularies by title-screened exposure alone."""
    visible, offers = split(work)
    alpha = (work / "alpha.bin").read_bytes()
    counts: array[int] = array("I", (work / "exposure.bin").read_bytes())
    if len(alpha) != len(counts) or counts.itemsize != 4:
        raise ValueError("Bad vocabulary counts")
    eligible = [
        i
        for i, (a, n) in enumerate(zip(alpha, counts, strict=True))
        if a and MINIMUM <= n <= LIMIT
    ]
    eligible.sort(key=lambda i: (counts[i], i))
    labels = set(eligible)
    extra = {i for i in offers if i < len(alpha) and counts[i]} - labels
    cues = {i for i in visible if i < len(alpha) and 0 < counts[i] <= LIMIT}
    # The extra words allow direct continuation tests even outside the range
    # for alternative central spellings. They never enlarge that range.
    store(work / "alphabetic.tsv", sorted(visible))
    store(work / "cues.tsv", sorted(cues))
    store(work / "rows.tsv", sorted(cues | extra))
    store(work / "central.tsv", eligible)
    store(work / "origins.tsv", eligible + sorted(extra))
    print(
        "eligible cue words",
        len(cues),
        "central alternatives",
        len(eligible),
        "extra offers",
        len(extra),
    )


if __name__ == "__main__":
    prepare(OUT)
