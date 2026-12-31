"""Reconstruct touching changes from an exchange and its earlier origin."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.mobility.admit import Edit, placements
from ai.training.simple.mobility.answers import contains
from ai.training.simple.mobility.corroborate import spelling
from ai.training.simple.mobility.positions import FILES, addresses, entries
from ai.training.simple.mobility.train import OUT, freeze, token_rows

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.simple.mobility.positions import Entry
    from ai.training.simple.mobility.train import Row


class Origin(NamedTuple):
    """An adjacent source-to-target interval and the direction from X."""

    side: int
    s: Row
    t: Row

    def join(self, x: Row, s: Row) -> Row:
        """Keep the two changing pieces in their original sequence."""
        return s + x if self.side < 0 else x + s

    def start(self, i: int) -> int:
        """Find the first source position of the entire Collection."""
        return i - len(self.s) if self.side < 0 else i

    def matches(self, row: Row, p: Edit, e: Entry) -> bool:
        """Require the exact adjacent origin and a genuinely new replacement."""
        j = p.i - len(self.s) if self.side < 0 else p.i + len(e.x)
        return (
            j >= 0 and row[j : j + len(self.s)] == self.s and not contains(row, self.t)
        )


class Joint(NamedTuple):
    """A fixed article position with both pieces, an optional rival and support."""

    kind: str
    chosen: bool
    row: int
    k: int
    i: int
    adjacent: Origin
    support: int
    rival: Row

    def alternatives(self, e: Entry) -> dict[str, Row]:
        """Make all counterfactual outputs for the shared interval."""
        adj = self.adjacent
        result = {
            "neither": adj.join(e.x, adj.s),
            "x-only": adj.join(e.y, adj.s),
            "s-only": adj.join(e.x, adj.t),
            "both": adj.join(e.y, adj.t),
        }
        if self.rival:
            result["common"] = adj.join(e.y, self.rival)
        return result

    def fields(self) -> tuple[str | int, ...]:
        """Keep a compact, deterministic reading and all needed controls."""
        a = self.adjacent
        return (
            self.kind,
            int(self.chosen),
            self.row,
            self.k,
            self.i,
            a.side,
            " ".join(a.s),
            " ".join(a.t),
            self.support,
            " ".join(self.rival),
        )


def published(path: Path, dictionary: list[Entry]) -> dict[int, Counter[Origin]]:
    """Count each publication witness once per pair of immediately adjoining intervals."""
    keys = {spelling(e): i for i, e in enumerate(dictionary)}
    data: defaultdict[tuple[int, Origin], set[int]] = defaultdict(set)
    with path.open(encoding="utf-8") as f:
        for raw in f:
            withheld, x, y, page, _, _, stage, sign, _, _, s, t = raw.rstrip(
                "\n"
            ).split("\t")
            k = keys.get((x, y))
            if (
                k is None
                or int(stage) > dictionary[k].round
                or int(withheld) != int(page) % 3
            ):
                continue
            anchor = Origin(int(sign), tuple(s.split()), tuple(t.split()))
            data[(k, anchor)].add(int(page))
    result: defaultdict[int, Counter[Origin]] = defaultdict(Counter)
    for (k, anchor), pages in data.items():
        result[k][anchor] = len(pages)
    return dict(result)


def admissions(path: Path, dictionary: list[Entry]) -> dict[int, list[Edit]]:
    """Read separately issued candidate choices, including conditional preferences."""
    support: defaultdict[int, list[Edit]] = defaultdict(list)
    keys = {spelling(e): i for i, e in enumerate(dictionary)}
    with path.open(encoding="utf-8") as f:
        for raw in f:
            page, i, x, y, depth, n, m, total = raw.rstrip("\n").split("\t")
            p = Edit(
                keys[(x, y)],
                int(page),
                int(i),
                int(depth),
                int(m),
                int(n),
                int(total),
                0,
            )
            support[p.row].append(p)
    return dict(support)


def majority(p: Edit) -> bool:
    """Use the same absolute requirement as for the original primary decision."""
    return p.y >= 2 and 2 * p.y > p.total


def independent(p: Edit, neighbor: Edit, dictionary: list[Entry]) -> Origin | None:
    """Join two separate offers only when they touch and share no token."""
    e = dictionary[p.k]
    other = dictionary[neighbor.k]
    if not set(e.x + e.y).isdisjoint(other.x + other.y):
        return None
    if p.i + len(e.x) == neighbor.i:
        return Origin(1, other.x, other.y)
    if neighbor.i + len(other.x) == p.i:
        return Origin(-1, other.x, other.y)
    return None


class Writer:
    """Make a double change at a fixed site without consulting the answer."""

    def __init__(
        self, dictionary: list[Entry], lessons: dict[int, Counter[Origin]]
    ) -> None:
        """Keep every observed origin and each stand-alone source's alternatives."""
        self.entries = dictionary
        self.lessons = lessons
        self.standalone: defaultdict[Row, list[Row]] = defaultdict(list)
        for e in sorted(dictionary, key=lambda t: (-t.support, t.y)):
            self.standalone[e.x].append(e.y)

    def rival(self, row: Row, e: Entry, a: Origin) -> Row:
        """Use the most supported admissible T without reference to this origin pair."""
        blocked = set(e.x + e.y)
        return next(
            (
                v
                for v in self.standalone[a.s]
                if blocked.isdisjoint(v) and not contains(row, v)
            ),
            (),
        )

    def pair(
        self, p: Edit, row: Row, others: list[Edit]
    ) -> Iterator[tuple[str, Origin, int]]:
        """Compare recorded joint positions and otherwise independent changes."""
        e = self.entries[p.k]
        teaching = self.lessons.get(p.k, Counter())
        seen = [a for a in teaching if a.matches(row, p, e)]
        if seen:
            a = min(seen, key=lambda t: (-teaching[t], -len(t.s), t.s, t.t, t.side))
            yield "lesson", a, teaching[a]
        available = []
        for q in others:
            adjacent = independent(p, q, self.entries)
            if adjacent is not None:
                available.append((q, adjacent))
        if available:
            q, a = max(available, key=lambda item: item[0].rank(self.entries))
            yield "independent", a, teaching[a]
        strict = [(q, a) for q, a in available if majority(q)]
        if strict:
            q, a = max(strict, key=lambda item: item[0].rank(self.entries))
            yield "independent-majority", a, teaching[a]

    def propose(
        self,
        rows: list[Row],
        active: dict[int, list[Edit]],
        chosen: set[tuple[int, int]],
    ) -> Iterator[Joint]:
        """Keep one offer under each procedure per X, Y and source article."""
        tallied = set()
        for page, options in sorted(active.items()):
            source = rows[page]
            for p in options:
                if not majority(p):
                    continue
                e = self.entries[p.k]
                best = (p.row, p.k) in chosen
                if best:
                    tallied.add((p.row, p.k))
                for method, a, count in self.pair(p, source, options):
                    if not a.matches(source, p, e):
                        raise ValueError("Invalid origin")
                    yield Joint(
                        method, best, page, p.k, p.i, a, count, self.rival(source, e, a)
                    )
        if tallied != chosen:
            raise ValueError("Could not reconstruct all primary actions")


def offers(path: Path) -> Iterator[Joint]:
    """Recover compound proposals even when S has no published competitor."""
    with path.open(encoding="utf-8") as f:
        for raw in f:
            label, best, page, k, i, side, s, t, n, z = raw.rstrip("\n").split("\t")
            a = Origin(int(side), tuple(s.split()), tuple(t.split()))
            yield Joint(
                label,
                best == "1",
                int(page),
                int(k),
                int(i),
                a,
                int(n),
                tuple(z.split()),
            )


def make(split: str, *, different: bool) -> None:
    """Publish one compound ledger with an ordinary-only denominator."""
    source, ledger = addresses(split, different=different)
    dest = ledger.with_suffix(".touching")
    dest.mkdir(exist_ok=True)
    dictionary = entries(OUT / "exchanges.tsv")
    origins = published(OUT / "ancestry.tsv", dictionary)
    writer = Writer(dictionary, origins)
    rows = list(token_rows(source))
    active = admissions(ledger.with_suffix(".majority.tsv"), dictionary)
    winners = {
        (p.row, p.k)
        for label, p in placements(ledger.with_suffix(".actions") / "one.tsv")
        if label == "joint"
    }
    counts: Counter[tuple[str, bool]] = Counter()
    with TemporaryDirectory(dir=dest) as tmp:
        target = Path(tmp) / "joints.tsv"
        with target.open("w", encoding="utf-8") as out:
            for v in writer.propose(rows, active, winners):
                print(*v.fields(), sep="\t", file=out)
                counts[(v.kind, v.chosen)] += 1
        path = target.replace(dest / target.name)
        freeze(dest, [path])
    print(
        path,
        len(rows),
        "source articles",
        len(winners),
        "primary actions",
        dict(counts),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=FILES)
    parser.add_argument("--different", action="store_true")
    args = parser.parse_args()
    make(args.split, different=args.different)
