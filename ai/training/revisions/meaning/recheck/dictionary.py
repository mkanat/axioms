"""Replay the document and dictionary comparisons from the training observations."""

from __future__ import annotations

import argparse
import sqlite3
from collections import defaultdict
from contextlib import closing
from dataclasses import dataclass, field
from fractions import Fraction
from itertools import product
from pathlib import Path
from struct import Struct
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Iterator
    from typing import BinaryIO

ROOT = Path("tmp/symbols")
TRAIN = ROOT / "revisions/meaning/train"
ENTRIES = ROOT / "entries"
EDIT = Struct("<3I24x")
RANGE = Struct("<2I")
VISIT = Struct("<5I")
type Pair = tuple[int, int]
type Graph = dict[int, dict[int, set[int]]]


def ordered(a: int, b: int) -> Pair:
    """Combine both directions of an exchange."""
    return (a, b) if a < b else (b, a)


@dataclass
class Lexicon:
    """Keep unordered judgments and the directed sources for subsequent checks."""

    kinds: dict[Pair, str] = field(default_factory=dict)
    senses: dict[Pair, set[Pair]] = field(default_factory=dict)
    lines: dict[Pair, set[tuple[str, str, str]]] = field(default_factory=dict)

    def literal(self, a: int, b: int) -> bool:
        """Require a source marker in a direction with an extracted sense."""
        return (a, b) in self.lines or (b, a) in self.lines

    def panels(self, x: int, y: int, z: int) -> Iterator[str]:
        """Check each additional restriction independently."""
        yield "sense"
        a, b = (x, y), (x, z)
        if self.literal(x, y) and self.literal(x, z):
            yield "literal"
        if self.senses.get(a, set()) & self.senses.get(b, set()):
            yield "one_sense"
            if self.lines.get(a, set()) & self.lines.get(b, set()):
                yield "one_definition"


def dictionary(names: list[str], entries: Path = ENTRIES) -> Lexicon:
    """Reject conflicting labels in either order, including whole entries."""
    ids = {word: i for i, word in enumerate(names) if i}
    links = Lexicon()
    query = """
        SELECT e.head, r.target, r.kind, e.id, r.sense
        FROM relations r JOIN entries e ON e.id = r.entry
        WHERE r.kind IN ('synonyms', 'antonyms') AND e.source = '' AND r.source = ''
    """
    database = (entries / "entries.sqlite").resolve().as_uri() + "?mode=ro"
    with closing(sqlite3.connect(database, uri=True)) as db:
        for head, target, kind, entry, sense in db.execute(query):
            if head == target or head not in ids or target not in ids:
                continue
            x, y = ids[head], ids[target]
            key = ordered(x, y)
            if links.kinds.setdefault(key, kind) != kind:
                links.kinds[key] = ""
            if sense >= 0:
                links.senses.setdefault((x, y), set()).add((entry, sense))
    links.kinds = {
        (a, b): k
        for (a, b), k in links.kinds.items()
        if k and ((a, b) in links.senses or (b, a) in links.senses)
    }
    with (entries / "direct.tsv").open(encoding="utf-8") as markers:
        for row in markers:
            head, target, kind, page, revision, line, *_ = row.split("\t")
            if head in ids and target in ids:
                x, y = ids[head], ids[target]
                if (x, y) in links.senses and links.kinds.get(ordered(x, y)) == kind:
                    links.lines.setdefault((x, y), set()).add((page, revision, line))
    return links


def observations(links: Lexicon, train: Path = TRAIN) -> tuple[dict[Pair, int], Graph]:
    """Count each page once, retaining page sets on all possible intermediary arms."""
    visits: dict[Pair, int | set[int]] = {}
    with (train / "edits").open("rb") as edits:
        while block := edits.read(EDIT.size * 8192):
            for page, x, y in EDIT.iter_unpack(block):
                key = ordered(x, y)
                previous = visits.setdefault(key, page)
                if isinstance(previous, set):
                    previous.add(page)
                elif previous != page:
                    visits[key] = {previous, page}
    direct: dict[Pair, int] = {}
    strong: Graph = defaultdict(dict)
    for pair, pages in visits.items():
        if pair in links.kinds:
            direct[pair] = 1 if isinstance(pages, int) else len(pages)
        if isinstance(pages, set):
            x, y = pair
            strong[x][y] = strong[y][x] = pages
    return direct, strong


def intermediaries(graph: Graph, x: int, y: int) -> int:
    """Count eligible Z with at least two independent pages on each arm."""
    left, right = graph.get(x, {}), graph.get(y, {})
    return sum(
        len(graph[z]) <= 64 and len(left[z] | right[z]) >= 4
        for z in left.keys() & right.keys()
    )


def sample(data: BinaryIO, offsets: bytes, term: int) -> dict[int, tuple[int, ...]]:
    """Read one ordinary sample, keyed by witness article."""
    start, total = RANGE.unpack_from(offsets, RANGE.size * term)
    data.seek(start * VISIT.size)
    length = min(total, 64)
    block = data.read(length * VISIT.size)
    result = {row[0]: row[1:] for row in VISIT.iter_unpack(block)}
    if len(result) != length:
        raise ValueError(f"Truncated sample or duplicate page for spelling {term}")
    return result


def signed(data: BinaryIO, offsets: bytes, a: int, b: int) -> int:
    """Count distinct common occupants at each offset after removing shared pages."""
    x, y = sample(data, offsets, a), sample(data, offsets, b)
    left, right = x.keys() - y.keys(), y.keys() - x.keys()
    return sum(
        len(({x[p][i] for p in left} & {y[p][i] for p in right}) - {0})
        for i in range(4)
    )


def strict(a: str, b: str) -> bool:
    """Require four or more letters and no shared three-letter sequence."""
    x, y = a.replace(" ", ""), b.replace(" ", "")
    return min(len(x), len(y)) >= 4 and all(
        x[i - 3 : i] not in y for i in range(3, len(x) + 1)
    )


class Support(NamedTuple):
    """Represent a known partner of the spelling under study."""

    partner: int
    primary: int
    ordinary: int
    apart: bool


type Rivals = dict[tuple[str, int, str], list[Support]]


def partners(names: list[str], links: Lexicon, train: Path = TRAIN) -> Rivals:
    """Classify only pairs with known labels. No stored forecasts enter this replay."""
    direct, graph = observations(links, train)
    offsets = (train / "ranges").read_bytes()
    candidates: Rivals = defaultdict(list)
    with (train / "samples").open("rb") as samples:
        for (x, y), kind in links.kinds.items():
            if set(names[x].split()) & set(names[y].split()):
                continue
            if (x, y) in direct:
                role, count = "pages", direct[(x, y)]
            else:
                role, count = "third", intermediaries(graph, x, y)
                if not count:
                    continue
            score = signed(samples, offsets, x, y)
            apart = strict(names[x], names[y])
            candidates[(role, x, kind)].append(Support(y, count, score, apart))
            candidates[(role, y, kind)].append(Support(x, count, score, apart))
    return candidates


@dataclass
class Counts:
    """Raw results for one source spelling and panel."""

    total: int = 0
    wins: int = 0
    ties: int = 0
    signed_wins: int = 0
    signed_ties: int = 0

    def add(self, a: Support, b: Support) -> None:
        """Compare a synonym with an antonym."""
        self.total += 1
        self.wins += a.primary > b.primary
        self.ties += a.primary == b.primary
        self.signed_wins += a.ordinary > b.ordinary
        self.signed_ties += a.ordinary == b.ordinary

    def average(self, *, control: bool) -> Fraction:
        """Use half credit for equal support."""
        w, t = (
            (self.signed_wins, self.signed_ties) if control else (self.wins, self.ties)
        )
        return Fraction(2 * w + t, 2 * self.total)


def save_pairs(folder: Path, links: Lexicon, rivals: Rivals) -> None:
    """Include unused labels so the comparison can also detect extra proposals."""
    matched = {
        (x, y): (role, primary, ordinary, int(apart))
        for (role, x, _), choices in rivals.items()
        for y, primary, ordinary, apart in choices
        if x < y
    }
    with (folder / "pairs").open("w", encoding="ascii") as pairs:
        for (x, y), kind in sorted(links.kinds.items()):
            print(x, y, kind, *matched.get((x, y), ("unused", 0, 0, 0)), file=pairs)


def run(folder: Path) -> None:
    """Report aggregate counts and preserve per-spelling numerators and denominators."""
    names = (TRAIN / "centers").read_text(encoding="utf-8").splitlines()
    links = dictionary(names)
    rivals = partners(names, links)
    folder.mkdir(exist_ok=True, parents=True)
    save_pairs(folder, links, rivals)
    groups: dict[tuple[str, str, str], dict[int, Counts]] = defaultdict(dict)
    for (role, x, kind), choices in rivals.items():
        if kind != "synonyms":
            continue
        for a, b in product(choices, rivals.get((role, x, "antonyms"), [])):
            for panel in links.panels(x, a.partner, b.partner):
                groups[(role, "all", panel)].setdefault(x, Counts()).add(a, b)
                if a.apart and b.apart:
                    groups[(role, "strict", panel)].setdefault(x, Counts()).add(a, b)
    fields = "rule screen panel"
    measures = "trials wins ties signed_wins signed_ties"
    print(fields, "origins", measures, "pct signed_pct")
    with (folder / "origins").open("w", encoding="ascii") as per_word:
        print(fields, "id", measures, file=per_word)
        for key, counts in sorted(groups.items()):
            for idx, c in sorted(counts.items()):
                print(
                    *key,
                    idx,
                    c.total,
                    c.wins,
                    c.ties,
                    c.signed_wins,
                    c.signed_ties,
                    file=per_word,
                )
            rows = counts.values()
            averages = [
                sum((c.average(control=control) for c in rows), Fraction())
                * 100
                / len(rows)
                for control in (False, True)
            ]
            print(
                *key,
                len(rows),
                sum(c.total for c in rows),
                sum(c.wins for c in rows),
                sum(c.ties for c in rows),
                sum(c.signed_wins for c in rows),
                sum(c.signed_ties for c in rows),
                *(f"{float(value):.10f}" for value in averages),
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    run(parser.parse_args().folder)
