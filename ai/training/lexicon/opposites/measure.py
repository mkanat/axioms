"""Check the forecasts on independent articles and parliamentary turns."""

from __future__ import annotations

import argparse
import subprocess
from array import array
from collections import defaultdict
from math import fsum
from typing import TYPE_CHECKING, NamedTuple

from ai.training.bridges.tables import PG
from ai.training.completion.index import ROOT
from ai.training.corpus.articles.index import shards
from ai.training.corpus.articles.lookup import Articles
from ai.training.lexicon.opposites.derive import compile_program, divisions
from ai.training.lexicon.opposites.screen import OUT

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

UNKNOWN = 2**32 - 1


class Part(NamedTuple):
    """An integer index with its document stops."""

    name: str
    index: Path
    limits: array[int]


def cuts(which: str) -> Iterator[Part]:
    """Treat one article or one uninterrupted parliamentary turn as a document."""
    if which == "speech":
        path = ROOT / "speech/index"
        yield Part("turns", path, array("I", (path / "starts").read_bytes()))
    elif which == "articles":
        a = Articles("train")
        first = 0
        for item in shards():
            positions = memoryview((item.directory / "starts").read_bytes()).cast("I")
            endpoints = array(
                "I",
                (
                    positions[a.rows[j] - item.first]
                    for j in range(first, first + item.pages + 1)
                ),
            )
            if endpoints[-1] != positions[-1]:
                raise ValueError("Invalid article ends")
            yield Part("page" + item.name, item.directory, endpoints)
            first += item.pages
        if first != len(a):
            raise ValueError("Missing training pages")
    else:
        raise ValueError("No such source")


def remap(source: Path, target: Path, words: dict[str, int]) -> None:
    """Give unseen spellings an ID which cannot match a learned response or End."""
    with source.open(encoding="utf-8") as f:
        ids = array("I", (words.get(w.removesuffix("\n"), UNKNOWN) for w in f))
    if ids[0]:
        raise ValueError("Start missing")
    with target.open("wb") as out:
        ids.tofile(out)


def sources(name: str) -> list[Path]:
    """Collect all eligible final positions using only the already fixed signs."""
    with (PG / "index/words").open(encoding="utf-8") as f:
        words = {word.removesuffix("\n"): i for i, word in enumerate(f)}
    gather = compile_program("gather")
    events = []
    for p in cuts(name):
        ends = OUT / (p.name + ".ends")
        mapping = OUT / (p.name + ".map")
        destination = OUT / (p.name + ".events")
        remap(p.index / "words", mapping, words)
        divisions(ends, p.limits, bytes([1]) * (len(p.limits) - 1))
        subprocess.run(
            [gather, OUT, p.index / "text", ends, destination, mapping], check=True
        )
        events.append(destination)
    return events


class Pair(NamedTuple):
    """One word and one interior, with first-on-page observations of both conditions."""

    x: int
    present: int
    absent: int
    first: int
    second: int

    def change(self) -> int:
        """Compare the two rates exactly, including equality."""
        return self.first * self.absent - self.second * self.present


def means(pairs: list[Pair]) -> tuple[int | float, ...]:
    """Use the same distribution of open prompts when the earlier origin is removed."""
    n = sum(t.present for t in pairs)
    controls = sum(t.absent for t in pairs)
    expected = fsum(t.second * t.present / t.absent for t in pairs)
    pre = fsum(t.first / t.present for t in pairs) / len(pairs)
    bare = fsum(t.second / t.absent for t in pairs) / len(pairs)
    return (
        len(pairs),
        len({t.x for t in pairs}),
        n,
        controls,
        sum(t.first for t in pairs),
        round(expected, 3),
        round(100 * pre, 5),
        round(100 * bare, 5),
        sum(t.change() > 0 for t in pairs),
        sum(t.change() < 0 for t in pairs),
    )


def panels(row: dict[str, int]) -> Iterator[str]:
    """Describe overlap and support at the same origin without using the answer."""
    yield "matched"
    if row["support"] >= 2:
        yield "supported"
    if row["other_support"] >= 2:
        yield "different"
    if row["present"] >= 10 and row["absent"] >= 10:
        yield "frequent"


def compare(source: Path, target: Path) -> None:
    """Report only the first occurrence per document per word and interior."""
    grouped: dict[tuple[str, str], list[Pair]] = defaultdict(list)
    with source.open(encoding="utf-8") as f:
        names = next(f).split()
        keys = [s.removesuffix("_present") for s in names if s.endswith("_present")]
        for line in f:
            d = dict(zip(names, map(int, line.split()), strict=True))
            if not d["absent"] or not d["present"]:
                continue
            for k in keys:
                t = Pair(
                    d["x"],
                    d["present"],
                    d["absent"],
                    d[k + "_present"],
                    d[k + "_absent"],
                )
                for p in panels(d):
                    grouped[(p, k)].append(t)
    with target.open("w", encoding="utf-8") as out:
        print(
            "panel method origins x present absent hits expected mean_present mean_absent plus minus",
            file=out,
        )
        for (p, k), v in grouped.items():
            print(p, k, *means(v), file=out)


def run(which: str) -> None:
    """Score openings using sealed replies, then examine common controls across pages."""
    events = sources(which)
    result = OUT / which
    subprocess.run([compile_program("score"), OUT, result, *events], check=True)
    compare(result.with_suffix(".paired"), result.with_suffix(".matched"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", choices=["articles", "speech"])
    run(parser.parse_args().source)
