"""Cross the assigned letter positions with three independently counted signs."""

from __future__ import annotations

import argparse
from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.initials.controls import marked
from ai.training.initials.discover import WORK as PRIMARY
from ai.training.initials.realign.marks.assign import HERE, METHODS, recover
from ai.training.initials.realign.writing import Gate, Generated, propose, winners
from ai.training.initials.scan import examples
from ai.training.initials.write import EMPTY, Choice, Lookup, Reading, load

if TYPE_CHECKING:
    from ai.training.initials.collect import Words
    from ai.training.initials.realign.grid import Rows
    from ai.training.initials.write import Table


BRANCHES = tuple((a, b) for a in METHODS for b in METHODS)
FULL = tuple(a + "-" + b for a, b in BRANCHES)
PINNED = ("keep-old", "cross-old")
ARM = (*FULL, *PINNED)
HEAD = ("row", "column", *(k + "." + m for k in METHODS for m in ("z", "pair")), *ARM)
type Background = dict[str, dict[str, Table]]


def background() -> Background:
    """Check every fallback denominator and the original two sets of winners."""
    out: Background = {b: {"z": {}, "pair": {}} for b in METHODS}
    with (HERE / "background.tsv").open(encoding="utf-8") as f:
        for line in f:
            side, key, n, first, z, second, pair = line.rstrip("\n").split("\t")
            cols = out[METHODS[int(side)]]
            if key in cols["z"]:
                raise ValueError("Repeated column")
            cols["z"][key] = Choice(int(n), int(first), z)
            cols["pair"][key] = Choice(int(n), int(second), pair)
    for b, cols in out.items():
        for target, table in cols.items():
            if sum(r.total for r in table.values()) != 40287470:
                raise ValueError("Incomplete training scan")
            if b == "near" and table != load(PRIMARY / f"revised.{target}", None):
                raise ValueError("Different original background counts")
    return out


def masks(a: str, b: str) -> Table:
    """Keep the most common letter positions under each observed pattern."""
    counts: Rows = Counter()
    with (HERE / f"{a}-{b}.cells").open(encoding="utf-8") as file:
        for line in file:
            key, mask, count = line.split()
            counts[(key, mask)] = int(count)
    if counts.total() != 1481975:
        raise ValueError("Missing successful alignment")
    return winners(counts)


class View(NamedTuple):
    """Read the row total and both literal decisions for one set of signs."""

    key: str
    total: int
    z: Gate
    pair: Gate

    def compact(self) -> tuple[str, str]:
        """Save both literal alternatives verbatim."""
        return self.z.baseline.text, self.pair.baseline.text


def literal(reader: Reading, background: Table, key: str, span: str) -> Gate:
    """Replace only the fallback when no repeated literal ending was observed."""
    parent = Gate.from_reading(reader, span)
    if reader.literal(span).support:
        return parent
    return Gate(background.get(key, EMPTY), parent.allowed)


class Writer:
    """Derive continuations from the visible prefix through the opening mark."""

    def __init__(self, lookup: Lookup) -> None:
        """Check inventory sizes before using any opening."""
        self.lookup = lookup
        self.skip = recover()
        self.columns = background()
        self.tables = {(a, b): masks(a, b) for a, b in BRANCHES}
        if self.tables[("near", "near")] != load(PRIMARY / "revised.mask", None):
            raise ValueError("Original alignment winner changed")
        for (a, b), counts in self.tables.items():
            original = self.tables[("near", b)]
            if counts.keys() != original.keys() or any(
                not c.total == original[k].total <= self.columns[b]["z"][k].total
                for k, c in counts.items()
            ):
                raise ValueError(
                    f"Assignment {a} altered available rows under {b} signs"
                )

    def read(self, r: Reading, b: str) -> View:
        """See the same opening under one revised set of omission marks."""
        key = marked(r.prior, self.skip[b])
        observed = self.columns[b]
        first = observed["z"]
        pair = observed["pair"]
        return View(
            key,
            first.get(key, EMPTY).total,
            literal(r, first, key, "z"),
            literal(r, pair, key, "pair"),
        )

    def generate(self, prior: Words) -> tuple[str, ...]:
        """Reuse the original preceding-word check and allowance for paragraph ends."""
        row = Reading(prior, self.lookup)
        view = {b: self.read(row, b) for b in METHODS}
        output = [s for v in view.values() for s in v.compact()]
        for (_, b), table in self.tables.items():
            v = view[b]
            choice = table.get(v.key, EMPTY)
            output.append(propose(prior, choice, v.total, v.z, v.pair).compact())
        old = view["near"]
        for k in ("keep", "cross"):
            v = view[k]
            choice = self.tables[(k, k)].get(v.key, EMPTY)
            output.append(propose(prior, choice, v.total, old.z, old.pair).compact())
        return tuple(output)


def readout(
    line: str,
) -> tuple[tuple[int, int], dict[str, tuple[str, str]], dict[str, Generated]]:
    """Decode one row without consulting the held-back answer."""
    row, col, *cells = line.rstrip("\n").split("\t")
    offset = 2 * len(METHODS)
    plain = {k: (cells[2 * i], cells[2 * i + 1]) for i, k in enumerate(METHODS)}
    projected = {
        arm: Generated.parse(s) for arm, s in zip(ARM, cells[offset:], strict=True)
    }
    return (int(row), int(col)), plain, projected


def write(split: str) -> None:
    """Keep all outputs aligned by location, including proposals that were unused."""
    w = Writer(Lookup.prepare(e.prior for e in examples(split)))
    with (HERE / f"{split}.outputs").open("w", encoding="utf-8") as f:
        f.write("\t".join(HEAD) + "\n")
        for e in examples(split):
            f.write("\t".join((str(e.row), str(e.column), *w.generate(e.prior))) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    write(parser.parse_args().split)
