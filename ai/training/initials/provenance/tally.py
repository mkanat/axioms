"""Check whether a whole label, the opening or just its pieces occurred in training."""

from __future__ import annotations

import argparse
import subprocess
from array import array
from collections import Counter
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import Index
from ai.training.corpus.articles.index import shards
from ai.training.corpus.articles.prepare import DEST
from ai.training.initials.collect import compress, positions
from ai.training.initials.discover import WORK
from ai.training.initials.inventory import omissions, project
from ai.training.initials.scan import END, MARK
from ai.training.initials.score import records
from ai.training.initials.write import load

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.initials.collect import Words
    from ai.training.initials.scan import Example
    from ai.training.initials.score import Row
    from ai.training.initials.write import Table

OUT = WORK.parent / "initial-method"


class Label(NamedTuple):
    """The short spelling and its candidate expansion, if one is available."""

    short: str
    long: Words

    def queries(self) -> tuple[Words, ...]:
        """Retain the opening parenthesis as a separate part of the prefix."""
        a = (self.short,)
        if not self.long:
            return (a,)
        prefix = (*self.long, MARK)
        return a, self.long, prefix, (*prefix, self.short, END)


def label(e: Example) -> Label | None:
    """Use the actual answer only to locate this observational comparison."""
    w = e.answer()
    if not w:
        return None
    mask = positions(e.prior, w)
    return Label(w, e.prior[-len(mask) :] if mask else ())


def projected(row: Row, masks: Table, skip: set[str]) -> Label | None:
    """Recover the writer's own positions, independently of the actual answer."""
    out = row.outputs
    single = out["z.#use"] == "1"
    pair = out["pair.#use"] == "1"
    if not (single or pair):
        return None
    prior = row.example.prior
    mask = masks[project(prior, skip).revised].text
    name = compress(prior, mask)
    if not name or name != out["revised"]:
        raise ValueError("Incorrect projected spelling")
    if (single and name != out["z.revised"]) or (
        pair and name + " )" != out["pair.revised"]
    ):
        raise ValueError("Supposed short form does not match the proposed spelling")
    return Label(name, prior[-len(mask) :])


def openings(split: str) -> Iterator[tuple[Row, Label | None, Label | None]]:
    """Keep the observed and proposed Collections separate on each opening."""
    masks = load(WORK / "revised.mask", None)
    skip = omissions()
    for row in records(split):
        target = label(row.example)
        guess = projected(row, masks, skip)
        if target or guess:
            yield row, target, guess


def queries(split: str) -> list[Words]:
    """Deduplicate only for lookup, preserving separate spellings of each key."""
    sought: set[Words] = set()
    for _, target, guess in openings(split):
        if target:
            sought.update(target.queries())
        if guess:
            sought.update(guess.queries())
    return sorted(sought)


def folded(words: Words) -> Words:
    """Use the same folding as the article index and preserve token boundaries."""
    return tuple(w.casefold() for w in words)


class Hit(NamedTuple):
    """Count occurrences, including overlaps, and retain one location."""

    n: int
    row: int
    col: int

    def plus(self, other: Hit) -> Hit:
        """Combine parts in corpus order."""
        return Hit(self.n + other.n, self.row, self.col) if self.n else other

    def line(self) -> str:
        """Use the same order as the direct search."""
        return f"{self.n}\t{self.row}\t{self.col}"


EMPTY = Hit(0, -1, -1)
type Results = dict[Words, Hit]


def starts(t: Index, codes: list[int]) -> Iterator[int]:
    """Find every match by the least frequent internal triple, without crossing rows."""
    if not codes or min(codes) <= 0:
        return
    n = len(codes)
    if n <= 3:
        for end in t.witnesses(codes, n):
            yield end - n + 1
        return
    offset, ends = min(
        ((j, t.witnesses(codes[j : j + 3], 3)) for j in range(n - 2)),
        key=lambda pair: len(pair[1]),
    )
    target = array("I", codes)
    for end in ends:
        first = end - offset - 2
        if first >= 0 and t.text[first : first + n] == target:
            yield first


def locate(t: Index, words: Words, first_row: int) -> Hit:
    """Count one Collection in one part of the training text."""
    codes = t.encode(words)
    if len(words) == 1:
        return Hit(t.frequency(codes[0]), -1, -1)
    first = len(t.text)
    count = 0
    for pos in starts(t, codes):
        first = min(first, pos)
        count += 1
    if count == 0:
        return EMPTY
    row = t.row(first)
    return Hit(count, row + first_row, first - t.starts[row])


def search(
    parts: Iterable[tuple[Path, int]], vocabulary: list[Words]
) -> tuple[Results, Counter[str]]:
    """Open one part at a time and count each folded query once per part."""
    counts: Results = dict.fromkeys(sorted({folded(q) for q in vocabulary}), EMPTY)
    frequencies: Counter[str] = Counter(
        dict.fromkeys({w for q in counts for w in q}, 0)
    )
    for directory, first_row in parts:
        t = Index(directory)
        for w in frequencies:
            frequencies[w] += t.frequency(t.ids.get(w, -1))
        for key, previous in counts.items():
            counts[key] = previous.plus(locate(t, key, first_row))
        del t
        print(
            directory.name,
            sum(bool(hit.n) for hit in counts.values()),
            "of",
            len(counts),
            "folded queries present so far",
            flush=True,
        )
    return counts, frequencies


def prepare(
    terms: list[Words], counts: Results, freq: Counter[str], dest: Path
) -> None:
    """Use a rare token to locate possible matches in the original text."""
    with (
        dest.with_suffix(".folded").open("w", encoding="utf-8") as out,
        dest.with_suffix(".keys").open("w", encoding="utf-8") as keys,
    ):
        for q in terms:
            words = folded(q)
            j = min(range(len(q)), key=lambda i: freq[words[i]])
            keys.write(f"{j}\t{' '.join(q)}\n")
            out.write(counts[words].line() + "\n")


def exact(keys: Path, source: Path, output: Path) -> None:
    """Scan the original tokens with their original case in a separate pass."""
    exe = keys.with_suffix(".count")
    subprocess.run(
        [
            "g++",
            "-std=c++20",
            "-O3",
            "-Wall",
            "-Wextra",
            "-Werror",
            Path(__file__).with_name("count.cpp"),
            "-o",
            exe,
        ],
        check=True,
    )
    subprocess.run([exe, keys, source, output], check=True)


def tally(split: str, *, raw_only: bool) -> None:
    """Keep only query strings, counts and positions in temporary files."""
    OUT.mkdir(exist_ok=True, parents=True)
    dest = OUT / split
    if not raw_only:
        terms = queries(split)
        hits, freq = search(((s.directory, s.first) for s in shards()), terms)
        prepare(terms, hits, freq, dest)
    exact(dest.with_suffix(".keys"), DEST / "train.txt", dest.with_suffix(".exact"))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--split", choices=("dev", "test"), default="dev")
    cli.add_argument("--raw-only", action="store_true")
    opts = cli.parse_args()
    tally(opts.split, raw_only=opts.raw_only)
