"""Locate each withheld marker using visible origins alone, then score separately."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import Articles
from ai.training.corpus.revisions.audit import SAMPLES, priority, sample
from ai.training.corpus.revisions.controls import (
    collections,
    common,
    placements,
    singles,
    withheld,
)
from ai.training.corpus.revisions.prepare import DEST, SPLITS

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.corpus.revisions.audit import Source
    from ai.training.corpus.revisions.controls import Article, Location

OFF = -1


def hide(article: Article, placeholder: str) -> Article:
    """Change the hidden word to a sentinel never available in the other version."""
    return [tuple(placeholder if withheld(w) else w for w in line) for line in article]


def questions(article: Article) -> Iterator[Location]:
    """Ask about every eligible original position, regardless of what survives."""
    for (word,), at in singles(placements(article, 1)).items():
        if word.isalpha() and withheld(word):
            yield at


def anchors(x: Article, y: Article, width: int) -> dict[Location, list[Location]]:
    """Find the centers of corresponding visible singletons and Collections."""
    groups: dict[Location, list[Location]] = defaultdict(list)
    increment = width // 2
    for _, (i, a), (j, b) in common(x, y, width, masked=None):
        groups[(i, j)].append((a + increment, b + increment))
    return groups


def nearest(points: list[Location], p: int) -> int:
    """Propose from the closest observed origin in original distance order."""
    if not points:
        return OFF
    a, b = points[0]
    return b + (p - a)


def accord(points: list[Location], p: int) -> tuple[int, int, int, int]:
    """Compare origins to the left, to the right and bounding the same interval."""
    left = next(((a, b) for a, b in points if a < p), None)
    right = next(((a, b) for a, b in points if a > p), None)
    first = p - left[0] + left[1] if left else OFF
    last = p - right[0] + right[1] if right else OFF
    if not left or not right:
        return first, last, OFF, OFF
    a, b = left
    c, d = right
    rescale = b + (2 * (d - b) * (p - a) + c - a) // (2 * (c - a)) if b < d else OFF
    return first, last, first if first == last else OFF, rescale


def project(points: list[Location], p: int, radius: int) -> dict[str, int]:
    """Honor signed displacements. Mirror flips the direction as a control."""
    ordered = sorted(points, key=lambda pair: (abs(pair[0] - p), pair[0]))
    far = [(a, b) for a, b in ordered if abs(a - p) >= 10 + radius]
    left, right, both, scale = accord(ordered, p)
    column = Counter(b + (p - a) for a, b in ordered)
    return {
        "near": nearest(ordered, p),
        "mirror": ordered[0][1] - (p - ordered[0][0]) if ordered else OFF,
        "column": column.most_common(1)[0][0] if column else OFF,
        "left": left,
        "right": right,
        "agree": both,
        "interval": scale,
        "far": nearest(far, p),
        "far_agree": accord(far, p)[2],
    }


class Forecast(NamedTuple):
    """Record the query coordinate and every proposed location, no text."""

    old: int
    at: int
    new: int
    strict: int
    options: tuple[int, ...]

    def line(self) -> str:
        """Store only integers with the same columns for each row."""
        return (
            "\t".join(
                map(str, (self.old, self.at, self.new, self.strict, *self.options))
            )
            + "\n"
        )


def methods() -> tuple[str, ...]:
    """Enumerate all independent columns in their fixed order."""
    names = ["start", "end", "relative"]
    names.extend(
        f"{family}_{key}" for family in ("word", "triple") for key in project([], 0, 0)
    )
    return tuple(names)


METHODS = methods()


class Writer:
    """Store only masked text, row assignments and visible anchors."""

    def __init__(self, x: Article, y: Article) -> None:
        """Independent sentinels guarantee that withheld positions never align."""
        self.x = hide(x, "\0old")
        self.y = hide(y, "\0new")
        self.rows = collections(self.x, self.y, hide=False)["ordered"]
        self.words = anchors(self.x, self.y, 1)
        self.triples = anchors(self.x, self.y, 3)

    def answer(self, i: int, p: int, old: int, new: int) -> Forecast:
        """Use neither the marker's spelling nor the list of newly hidden slots."""
        j = self.rows.pick(i).row
        if j < 0:
            return Forecast(old + i, p, OFF, 0, (OFF,) * len(METHODS))
        m, n = len(self.x[i]), len(self.y[j])
        guesses = [
            p,
            p + n - m,
            (2 * p + 1) * n // (2 * m),
            *project(self.words.get((i, j), []), p, 0).values(),
            *project(self.triples.get((i, j), []), p, 1).values(),
        ]
        options = tuple(pos if 0 <= pos < n else OFF for pos in guesses)
        return Forecast(
            old + i, p, new + j, int(self.rows.assess(i) == "retained"), options
        )


def prepared(split: str) -> Iterator[Source]:
    """Choose pages as in the marker audit."""
    yield from sample(split, Articles(split), SAMPLES[split])


def write(split: str) -> None:
    """Publish all answers before any comparison with the later words."""
    target = DEST / f"{split}.locations.tsv"
    with TemporaryDirectory(dir=DEST) as temp:
        output = Path(temp) / "offers"
        with output.open("w", encoding="ascii") as rows:
            print("old", "at", "new", "strict", *METHODS, sep="\t", file=rows)
            for source in prepared(split):
                reader = Writer(source.x, source.y)
                for i, p in questions(source.x):
                    rows.write(reader.answer(i, p, source.old, source.new).line())
        output.replace(target)


def offers(split: str) -> Iterator[Forecast]:
    """Check the integer format before examining any reference position."""
    with (DEST / f"{split}.locations.tsv").open(encoding="ascii") as rows:
        if next(rows).split() != ["old", "at", "new", "strict", *METHODS]:
            raise ValueError("Column mismatch")
        for row in rows:
            old, at, new, strict, *options = map(int, row.split())
            if (
                len(options) != len(METHODS)
                or min(options) < OFF
                or strict not in {0, 1}
            ):
                raise ValueError("Malformed answer")
            yield Forecast(old, at, new, strict, tuple(options))


class Probe(NamedTuple):
    """Proceed from an issued answer to its exact spelling positions."""

    old: int
    at: int
    chosen: int
    strict: int
    options: tuple[int, ...]
    locations: set[Location]


def select(
    source: Source, rows: Iterator[Forecast]
) -> Iterator[tuple[str, Probe, bool]]:
    """Pick one query per paragraph independently of the issued opinions."""
    positions: dict[str, set[Location]] = defaultdict(set)
    for (word,), at in placements(source.y, 1):
        positions[word].add(at)
    picked: dict[str, dict[int, tuple[int, Probe]]] = defaultdict(dict)
    for i, p in questions(source.x):
        result = next(rows)
        if result.old != source.old + i or result.at != p:
            raise ValueError("Wrong query order")
        j = result.new - source.new if result.new != OFF else OFF
        if (
            not OFF <= j < len(source.y)
            or (j == OFF and result.options != (OFF,) * len(METHODS))
            or (j != OFF and max(result.options) >= len(source.y[j]))
        ):
            raise ValueError("Proposed position outside the selected paragraph")
        word = source.x[i][p]
        locations = positions[word]
        rank = priority("marker", word)
        probe = Probe(i, p, j, result.strict, result.options, locations)
        for label in ("old", "shared") if len(locations) == 1 else ("old",):
            if i not in picked[label] or picked[label][i][0] > rank:
                picked[label][i] = (rank, probe)
    for panel, items in picked.items():
        first = min(items, key=lambda r: priority("first", source.old + r))
        for _, probe in items.values():
            yield panel, probe, probe.old == first


def groups(probe: Probe, source: Source, *, first: bool) -> Iterator[str]:
    """Use the observed displacement only for diagnostics after publication."""
    yield "all"
    if first:
        yield "one_per_page"
    if probe.strict:
        yield "strict"
    if len(probe.locations) == 1:
        ((j, q),) = probe.locations
        if source.x[probe.old] != source.y[j]:
            yield "changed"
            if probe.strict:
                yield "strict_changed"
        if (
            probe.at != q
            and len(source.x[probe.old]) - probe.at != len(source.y[j]) - q
        ):
            yield "both_moved"


class Stats:
    """Count wrong offers and abstentions against the same denominator."""

    def __init__(self) -> None:
        """Keep all count comparisons paired."""
        self.data: dict[tuple[str, str, str], Counter[str]] = defaultdict(Counter)

    def count(self, panel: str, label: str, probe: Probe) -> None:
        """Credit the marker only at its actual row and position."""
        hit = {(probe.chosen, p) for p in probe.options if p != OFF} & probe.locations
        present = any(j == probe.chosen for j, _ in probe.locations)
        start = (probe.chosen, probe.options[0]) in hit
        word = (probe.chosen, probe.options[3]) in hit
        for method, q in zip(METHODS, probe.options, strict=True):
            correct = (probe.chosen, q) in hit
            line = self.data[(panel, label, method)]
            line["n"] += 1
            line["survived"] += bool(probe.locations)
            line["in_row"] += present
            line["issued"] += q != OFF
            line["right"] += correct
            line["wrong"] += q != OFF and not correct
            line["gain_start"] += correct and not start
            line["loss_start"] += start and not correct
            line["gain_word"] += correct and not word
            line["loss_word"] += word and not correct

    def report(self) -> None:
        """Write a separate row per method and subset."""
        columns = (
            "n",
            "survived",
            "in_row",
            "issued",
            "right",
            "wrong",
            "gain_start",
            "loss_start",
            "gain_word",
            "loss_word",
        )
        print("panel", "subset", "method", *columns, sep="\t")
        for (panel, label, method), stats in sorted(self.data.items()):
            print(panel, label, method, *(stats[k] for k in columns), sep="\t")


def score(split: str) -> None:
    """Read the published table in full including every unselected probe."""
    rows = offers(split)
    counts = Stats()
    for source in prepared(split):
        for panel, probe, first in select(source, rows):
            for label in groups(probe, source, first=first):
                counts.count(panel, label, probe)
    if next(rows, None):
        raise ValueError("Unassigned forecasts")
    counts.report()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("write", "score"))
    parser.add_argument("split", choices=SPLITS)
    args = parser.parse_args()
    if args.mode == "write":
        write(args.split)
    else:
        score(args.split)
