"""Measure generation separately from the rotation and ranking controls."""

from __future__ import annotations

import argparse
from statistics import median
from time import perf_counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT
from ai.training.phrasing.ordering.positions import LIMIT, shift, witnesses
from ai.training.phrasing.ordering.run import OUT, Reader, best
from ai.training.phrasing.ordering.search import focus, sites
from ai.training.phrasing.score import saved

if TYPE_CHECKING:
    from ai.training.phrasing.ordering.positions import Origin, Pair, Shift
    from ai.training.phrasing.ordering.rank import Rank
    from ai.training.phrasing.ordering.search import Focus


class Discovery(NamedTuple):
    """Keep the witness list so we can exclude particular subject articles."""

    pairs: list[Pair]
    winner: Shift


def discover(reader: Reader, at: Origin) -> Discovery:
    """Time acquisition for a new origin and check two disjoint sets separately."""
    table = reader.book.table
    n = table.frequency(at.code)
    stride = max(1, 1 + (n - 1) // LIMIT)
    start = perf_counter()
    pairs = sorted(set(witnesses(reader.book, reader.text.case, at)))
    middle = perf_counter()
    winner = shift(table, pairs)
    end = perf_counter()

    def describe(s: Shift) -> str:
        return f"{table.words[s.first]}/{table.words[s.second]} {s.direct}-{s.reverse}"

    print(
        table.words[at.code],
        "records",
        len(range(0, n, stride)),
        "pairs",
        len(pairs),
        "scan/match",
        round(middle - start, 3),
        round(end - middle, 3),
        "overall",
        describe(winner),
        "halves",
        describe(shift(table, pairs[::2])),
        describe(shift(table, pairs[1::2])),
        flush=True,
    )
    return Discovery(pairs, winner)


class Reading(NamedTuple):
    """Describe new article searches separately from visits to the last pool."""

    fresh: bool
    lookups: int
    places: int
    titles: int
    seconds: float
    answer: str


def propose(reader: Reader, source: Focus, learned: Shift) -> Reading:
    """Construct just the ordered answer from the same rows as the full run."""
    t = reader.book.table
    pair = (learned.first, learned.second)
    centers = {x.word for x in sites(t, source.words, pair)} if source.cues else set()
    previous = reader.last
    start = perf_counter()
    pool = reader.pool(source, pair)
    scores: dict[str, Rank] = {}
    for candidate, placements in pool.rows:
        for observation in placements:
            if (observation.left.anchor, observation.right.anchor) == pair:
                scores[candidate.title] = max(
                    scores.get(candidate.title, ()), observation.rank()
                )
    result = best(scores)
    return Reading(
        pool is not previous,
        len(centers),
        sum(t.frequency(x) for x in centers),
        len(pool.rows),
        perf_counter() - start,
        result,
    )


def spread(data: list[int] | list[float]) -> str:
    """Report median and range for the local run."""
    return (
        f"{median(data):.4g} ({min(data):.4g} to {max(data):.4g})" if data else "none"
    )


def benchmark(source: str) -> None:
    """Check agreement with the full predictions while counting search work."""
    records = saved(OUT / f"{source}-test.tsv")
    start = perf_counter()
    reader = Reader(ROOT / source)
    print("load", round(perf_counter() - start, 3), flush=True)
    discoveries: dict[Origin, Discovery] = {}
    selection = []
    exclusions = []
    fresh = []
    reused = []
    for record in records:
        begin = perf_counter()
        chosen = focus(reader.book, reader.study.question(record["prompt"]))
        selection.append(perf_counter() - begin)
        if not chosen:
            if record["ordered"]:
                raise ValueError("Subject selection changed")
            continue
        if chosen.at not in discoveries:
            discoveries[chosen.at] = discover(reader, chosen.at)
        discovery = discoveries[chosen.at]
        winner = discovery.winner
        eligible = [p for p in discovery.pairs if chosen.row not in p]
        if len(eligible) != len(discovery.pairs):
            begin = perf_counter()
            winner = shift(reader.book.table, eligible)
            exclusions.append(perf_counter() - begin)
        found = propose(reader, chosen, winner)
        if found.answer != record["ordered"]:
            raise ValueError("Prediction changed")
        if found.fresh:
            fresh.append(found)
        else:
            reused.append(found.seconds)
    print(
        "selection",
        len(selection),
        spread(selection),
        "recounts",
        len(exclusions),
        spread(exclusions),
    )
    print(
        "fresh",
        len(fresh),
        "lookups",
        spread([x.lookups for x in fresh]),
        "places",
        spread([x.places for x in fresh]),
        "titles",
        spread([x.titles for x in fresh]),
    )
    print(
        "fresh seconds",
        spread([x.seconds for x in fresh]),
        "reused",
        len(reused),
        spread(reused),
    )
    print(
        "all predictions verified",
        len(records),
        "seconds",
        round(perf_counter() - start, 3),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--source", choices=["structured", "encyclopedia"], default="structured"
    )
    benchmark(parser.parse_args().source)
