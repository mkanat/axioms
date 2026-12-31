"""Commit to a new wording before reading any words of the second introduction."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.mobility.positions import (
    FILES,
    METHODS,
    addresses,
    claims,
    entries,
)
from ai.training.simple.mobility.prefer import KEYS, PREFER
from ai.training.simple.mobility.train import OUT, freeze, token_rows

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.simple.mobility.positions import Claim, Entry, Support
    from ai.training.simple.mobility.train import Row


class Edit(NamedTuple):
    """An actual placement with an auditable reference to its ordinary question."""

    k: int
    row: int
    i: int
    depth: int
    x: int
    y: int
    total: int
    familiar: int

    def rank(self, dictionary: list[Entry]) -> tuple[Fraction, int, int, int, int, int]:
        """Compare expected support, count, position matches, width and location."""
        return (
            Fraction(self.y, self.total),
            self.y,
            self.depth,
            len(dictionary[self.k].x),
            -self.i,
            -self.k,
        )


def edit(c: Claim, s: Support) -> Edit:
    """Expose all inputs to a publishing decision in the ledger."""
    return Edit(c.k, c.row, c.i, s.depth, s.x, s.y, s.total, c.counts["exact"].total)


def strong(s: Support) -> bool:
    """At least two agreements and a strict majority counting every outcome."""
    return s.y >= 2 and 2 * s.y > s.total


class Choices:
    """Keep a single choice per article per procedure and all primary actions."""

    def __init__(self, dictionary: list[Entry], gates: dict[int, list[str]]) -> None:
        """Start with no placements or article counts."""
        self.dictionary = dictionary
        self.gates = gates
        self.selected: defaultdict[str, dict[int, Edit]] = defaultdict(dict)
        self.opportunities: Counter[str] = Counter()
        self.primary: defaultdict[int, list[Edit]] = defaultdict(list)

    def choose(self, method: str, proposal: Edit) -> None:
        """Retain the strongest published change for this article."""
        self.opportunities[method] += 1
        row = proposal.row
        previous = self.selected[method].get(row)
        if previous is None or proposal.rank(self.dictionary) > previous.rank(
            self.dictionary
        ):
            self.selected[method][row] = proposal

    def visit(self, c: Claim, source: Row) -> None:
        """Check a single change under every planned reading of the positions."""
        for name, s in c.counts.items():
            if strong(s):
                self.choose(name, edit(c, s))
        s = c.counts["joint"]
        if s.y <= s.x:
            return
        proposal = edit(c, s)
        self.choose("favored", proposal)
        if s.y >= 2:
            self.choose("favored-twice", proposal)
        if not strong(s):
            return
        self.primary[c.row].append(proposal)
        e = self.dictionary[c.k]
        for r in range(e.round, 3):
            self.choose(f"through-{r}", proposal)
        for label in self.gates.get(c.k, []):
            self.choose(label, proposal)
        if c.counts["exact"].total:
            self.choose("both-edges", proposal)
        else:
            self.choose("new-edges", proposal)
        if not set(e.y).intersection(source):
            self.choose("all-new", proposal)
        if len(e.x) > 1 or len(e.y) > 1:
            self.choose("collection", proposal)

    def singles(self) -> Iterator[tuple[str, Edit]]:
        """Publish the winning isolated changes."""
        for name, by_row in sorted(self.selected.items()):
            for row in sorted(by_row):
                yield name, by_row[row]

    def several(self) -> Iterator[tuple[str, Edit]]:
        """More than one change is possible if no immediate neighbor is lost."""
        for page, proposals in sorted(self.primary.items()):
            previous = self.selected["joint"][page]
            ordered = sorted(
                proposals, key=lambda p: p.rank(self.dictionary), reverse=True
            )
            if ordered[0] != previous:
                raise ValueError("Top-ranked change lost")
            for proposal in compatible(ordered, self.dictionary):
                yield "together", proposal


def compatible(ordered: Iterable[Edit], dictionary: list[Entry]) -> Iterator[Edit]:
    """Take non-touching edits in priority order, suppressing repeated Y."""
    forbidden: set[int] = set()
    used: set[Row] = set()
    for p in ordered:
        e = dictionary[p.k]
        end = p.i + len(e.x)
        if e.y in used or not forbidden.isdisjoint(range(p.i, end)):
            continue
        used.add(e.y)
        forbidden.update(range(p.i - 1, end + 1))
        yield p


def written(source: Row, edits: Iterable[Edit], dictionary: list[Entry]) -> Row:
    """Apply changes simultaneously to the case-folded complete introduction."""
    output = []
    end = 0
    for p in sorted(edits, key=lambda t: t.i):
        e = dictionary[p.k]
        if p.i < end or source[p.i : p.i + len(e.x)] != e.x:
            raise ValueError("Invalid change")
        output.extend(source[end : p.i])
        output.extend(e.y)
        end = p.i + len(e.x)
    output.extend(source[end:])
    return tuple(output)


def restrictions(dictionary: list[Entry]) -> dict[int, list[str]]:
    """Check reciprocal preferences in the published training table."""
    tags: defaultdict[int, list[str]] = defaultdict(list)
    for name in ("initial-strict", "final-strict"):
        keep = set(entries(OUT / "strong" / f"{name}.tsv"))
        for k, e in enumerate(dictionary):
            if e in keep:
                tags[k].append(name)
    for key in KEYS:
        for count in ("count", "share"):
            name = f"{key}-{count}-strict"
            keep = set(entries(PREFER / f"{name}.tsv"))
            for k, e in enumerate(dictionary):
                if e in keep:
                    tags[k].append(name)
    return dict(tags)


def write_lines(items: Iterable[tuple[str, Edit]], path: Path) -> None:
    """Keep raw placements, never the text against which they will be evaluated."""
    with path.open("w", encoding="utf-8") as out:
        for name, p in items:
            print(name, *p, sep="\t", file=out)


def placements(path: Path) -> Iterator[tuple[str, Edit]]:
    """Recover requested changes and their decisions."""
    with path.open(encoding="utf-8") as f:
        for raw in f:
            name, *columns = raw.rstrip("\n").split("\t")
            yield name, Edit(*map(int, columns))


def issue(split: str, *, different: bool) -> None:
    """Publish selected placements for isolated and simultaneous changes."""
    source, ledger = addresses(split, different=different)
    dictionary = entries(OUT / "exchanges.tsv")
    visible = list(token_rows(source))
    decisions = Choices(dictionary, restrictions(dictionary))
    for c in claims(ledger):
        decisions.visit(c, visible[c.row])
    dest = ledger.with_suffix(".actions")
    dest.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=dest) as tmp:
        stage = Path(tmp)
        write_lines(decisions.singles(), stage / "one.tsv")
        write_lines(decisions.several(), stage / "together.tsv")
        grouped: defaultdict[int, list[Edit]] = defaultdict(list)
        for _, p in placements(stage / "together.tsv"):
            grouped[p.row].append(p)
        with (stage / "paragraphs.tsv").open("w", encoding="utf-8") as out:
            for row, changes in sorted(grouped.items()):
                result = written(visible[row], changes, dictionary)
                print(row, " ".join(result), sep="\t", file=out)
        names = sorted(set(METHODS) | decisions.opportunities.keys())
        with (stage / "counts.tsv").open("w", encoding="utf-8") as out:
            for name in names:
                print(
                    name,
                    decisions.opportunities[name],
                    len(decisions.selected[name]),
                    sep="\t",
                    file=out,
                )
        files = [p.replace(dest / p.name) for p in sorted(stage.iterdir())]
        freeze(dest, files)
    print(
        dest,
        len(visible),
        "ordinary articles",
        decisions.opportunities["joint"],
        "possible changes",
        len(grouped),
        "changed articles",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=FILES)
    parser.add_argument("--different", action="store_true")
    args = parser.parse_args()
    issue(args.split, different=args.different)
