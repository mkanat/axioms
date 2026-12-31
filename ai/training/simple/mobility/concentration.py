"""Measure changes with and without the recurrent spellings and placements."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.mobility.admit import placements, written
from ai.training.simple.mobility.answers import articles
from ai.training.simple.mobility.changes import assess
from ai.training.simple.mobility.combined import outside
from ai.training.simple.mobility.positions import FILES, addresses, entries
from ai.training.simple.mobility.train import OUT

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

    from ai.training.simple.mobility.admit import Edit
    from ai.training.simple.mobility.answers import Article
    from ai.training.simple.mobility.changes import Check
    from ai.training.simple.mobility.combined import Frame
    from ai.training.simple.mobility.positions import Entry
    from ai.training.simple.mobility.train import Row

CORE = (
    "joint",
    "all",
    "left",
    "right",
    "near",
    "back",
    "through-1",
    "through-2",
    "initial-strict",
    "final-strict",
    "near_back-share-strict",
    "near_fresh-share-strict",
)


class Offer(NamedTuple):
    """A single published and scored article change."""

    edit: Edit
    pair: Entry
    frame: Frame
    outcome: Check
    order: bytes
    clear: bool
    fresh: bool


def ordinary(row: Row, p: Edit, e: Entry) -> bool:
    """Exclude noninitial capitals on X and digits up to three positions either side."""
    end = p.i + len(e.x)
    capital = any(w[:1].isupper() for w in row[max(1, p.i) : end])
    neighbors = (*row[max(0, p.i - 3) : p.i], *row[end : end + 3])
    numbers = any(c.isdigit() for w in neighbors for c in w)
    return not capital and not numbers


def observations(a: Article, original: Row, p: Edit, dictionary: list[Entry]) -> Offer:
    """Compute all screens and scores, retaining the order independent of them."""
    e = dictionary[p.k]
    frame = outside(a.ordinary, p.i, len(e.x))
    check = assess(a, e, p, written(a.ordinary, [p], dictionary))
    clear = a.clean and ordinary(original, p, e)
    return Offer(p, e, frame, check, a.order, clear, set(e.y).isdisjoint(a.ordinary))


def varied(ordered: Iterable[Offer]) -> Iterator[Offer]:
    """Take each full phrase and each signed frame at most once."""
    words: set[Row] = set()
    frames: set[Frame] = set()
    for offer in ordered:
        e = offer.pair
        if offer.frame in frames or e.x in words or e.y in words:
            continue
        words.update([e.x, e.y])
        frames.add(offer.frame)
        yield offer


def subsets(items: list[Offer]) -> Iterator[tuple[str, list[Offer]]]:
    """Count concentration without subsampling on success or lexical evidence."""
    order = sorted(items, key=lambda v: v.order)
    yield "all", order
    yield "one-pair", list({v.edit.k: v for v in reversed(order)}.values())
    yield "one-frame", list({v.frame: v for v in reversed(order)}.values())
    yield "varied", list(varied(order))
    common = {k for k, _ in Counter(v.edit.k for v in order).most_common(10)}
    common_edges = {k for k, _ in Counter(v.frame for v in order).most_common(10)}
    yield (
        "outside-top",
        [v for v in order if v.edit.k not in common and v.frame not in common_edges],
    )
    yield "no-part-copied", [v for v in order if v.fresh]
    yield "no-cues", [v for v in order if v.clear]
    yield "no-cues-or-copy", [v for v in order if v.clear and v.fresh]


def tally(data: list[Offer]) -> tuple[int, ...]:
    """Count hits and losses separately at the granularity of each local decision."""
    results = [v.outcome for v in data]
    return (
        len(data),
        len({v.edit.k for v in data}),
        len({v.frame for v in data}),
        sum(v.status == 2 for v in results),
        sum(v.status == 1 for v in results),
        sum(v.status == 3 for v in results),
        sum(v.status == 0 for v in results),
        sum(v.status == 4 for v in results),
        sum(v.y_near for v in results),
        sum(v.x_near for v in results),
        sum(v.y_wide for v in results),
        sum(v.x_wide for v in results),
    )


def matched(
    ours: list[Offer], other: list[Offer], dictionary: list[Entry]
) -> Iterator[tuple[str, list[Offer], list[Offer]]]:
    """Compare at equal action counts and on exactly the same article IDs."""
    n = min(len(ours), len(other))

    def best(options: list[Offer]) -> list[Offer]:
        return sorted(
            options, key=lambda t: (t.edit.rank(dictionary), t.order), reverse=True
        )[:n]

    yield "same-count", best(ours), best(other)
    common = {v.edit.row for v in ours} & {v.edit.row for v in other}
    yield (
        "same-pages",
        [v for v in ours if v.edit.row in common],
        [v for v in other if v.edit.row in common],
    )


def write(
    folder: Path, groups: dict[str, list[Offer]], dictionary: list[Entry]
) -> None:
    """Retain full denominators under each discount and equal-coverage comparison."""
    header = (
        "n",
        "links",
        "frames",
        "y",
        "x",
        "both",
        "neither",
        "blank",
        "near_y",
        "near_x",
        "wide_y",
        "wide_x",
    )
    with (folder / "concentration.tsv").open("w", encoding="utf-8") as f:
        print("method", "scope", *header, sep="\t", file=f)
        for method in CORE:
            for name, data in subsets(groups[method]):
                print(method, name, *tally(data), sep="\t", file=f)
    with (folder / "coverage.tsv").open("w", encoding="utf-8") as f:
        print("against", "scope", "method", *header, sep="\t", file=f)
        for method in CORE:
            if method == "joint":
                continue
            for label, x, y in matched(groups["joint"], groups[method], dictionary):
                print(method, label, "joint", *tally(x), sep="\t", file=f)
                print(method, label, method, *tally(y), sep="\t", file=f)


def evaluate(split: str, *, different: bool) -> None:
    """Recheck the actual actions with stricter screens on repeated contexts."""
    source, ledger = addresses(split, different=different)
    rows = articles(split, different=different)
    raw = [
        tuple(line.rstrip("\n").split(" "))
        for line in source.read_text(encoding="utf-8").splitlines(keepends=True)
    ]
    if len(rows) != len(raw):
        raise ValueError("Case-preserving row mismatch")
    dictionary = entries(OUT / "exchanges.tsv")
    groups: defaultdict[str, list[Offer]] = defaultdict(list)
    for name, p in placements(ledger.with_suffix(".actions") / "one.tsv"):
        if name in CORE:
            groups[name].append(observations(rows[p.row], raw[p.row], p, dictionary))
    folder = ledger.with_suffix(".scores")
    folder.mkdir(exist_ok=True)
    write(folder, groups, dictionary)
    print(folder, "screened", len(groups["joint"]), "placements", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=FILES)
    parser.add_argument("--different", action="store_true")
    args = parser.parse_args()
    evaluate(args.split, different=args.different)
