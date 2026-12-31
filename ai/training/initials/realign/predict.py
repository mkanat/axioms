"""Restore positions given an observed abbreviation, without opening any checks."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from typing import TYPE_CHECKING

from ai.training.initials.controls import marked
from ai.training.initials.realign.grid import Grid, base, load, save, seed_choices
from ai.training.initials.realign.learn import inputs
from ai.training.initials.realign.paths import WORK, Uses, markers, paths
from ai.training.initials.scan import examples

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.initials.collect import Words
    from ai.training.initials.realign.grid import Rows, Selection
    from ai.training.initials.realign.paths import Paths


SAME_SIGNS = (
    "use-near",
    "use-far",
    "use-caps",
    "use-keep",
    "use-both",
    "use-of",
    "once",
    "cross",
    "later",
    "previous",
)
PART = {"fresh": "0", "forward": "0", "01": "01", "23": "23"}
SOURCE = ("a", "b", "a01", "b01")
type Index = tuple[int, int]


def side(short: str) -> str:
    """Keep the entire spelling in one of two disjoint source vocabularies."""
    return "ab"[sha256(("letter label/" + short).encode()).digest()[0] % 2]


def groups(short: str, group: str) -> tuple[str, ...]:
    """Also test vocabulary transfer using only the first two article groups."""
    s = side(short)
    return (s, s + "01") if group in {"0", "1"} else (s,)


def split_labels() -> None:
    """Compute omission marks and columns using only repetitions of other labels."""
    usage = {g: Uses() for g in SOURCE}
    counts: dict[str, Rows] = defaultdict(Counter)
    for src in inputs():
        if len(src.options) == 1:
            for g in groups(src.short, src.group):
                usage[g].add(src.prior, src.options[0])
    lists = {g: usage[g].markers() for g in SOURCE}
    for src in inputs():
        if len(src.options) == 1:
            for g in groups(src.short, src.group):
                counts[g][(marked(src.prior, lists[g]), src.options[0])] += 1
    for g in SOURCE:
        print(g, len(lists[g]), len(counts[g]), counts[g].total())
        save(g, counts[g])
        (WORK / (g + ".words")).write_text(
            "".join(w + "\n" for w in sorted(lists[g])), encoding="utf-8"
        )


class Tables:
    """Select a legal order by reading the requested training columns."""

    def __init__(self) -> None:
        """Read no test data."""
        self.skip = markers()
        for name in SOURCE:
            self.skip[name] = set(
                (WORK / (name + ".words")).read_text(encoding="utf-8").splitlines()
            )
        self.tables = {
            name: Grid(load(name))
            for name in ("single", "case", "spellings", *SAME_SIGNS, *PART, *SOURCE)
        }

    def decide(self, prior: Words, short: str, options: Paths) -> Selection:
        """Align a single abbreviation using each source in turn."""
        result = seed_choices(prior, options, self.skip["0123"], self.tables)
        key = marked(prior, self.skip["0123"])
        for name in SAME_SIGNS:
            result[name] = self.tables[name].decide(key, options)
        for name, source in PART.items():
            result[name] = self.tables[name].decide(
                marked(prior, self.skip[source]), options
            )
        reduced = base(prior, options, self.skip["01"])
        for name in ("keep", "both"):
            result[name + "01"] = reduced[name]
        other = "b" if side(short) == "a" else "a"
        for suffix in ("", "01"):
            tag = other + suffix
            result["otherS" + suffix] = self.tables[tag].decide(
                marked(prior, self.skip[tag]), options
            )
        if not set(result.values()) <= set(options):
            raise ValueError("Ineligible response")
        return result


def run(split: str) -> None:
    """Assign every ambiguity, including those internal to a fixed phrase."""
    tables = Tables()
    counts: Counter[str] = Counter()
    unique: set[str] = set()
    with (WORK / f"{split}.positions").open("w", encoding="utf-8") as stream:
        for e in examples(split):
            counts["all"] += 1
            short = e.answer()
            if not short:
                continue
            counts["form"] += 1
            options = paths(e.prior, short)
            if not options:
                continue
            counts["aligned"] += 1
            if len(options) == 1:
                continue
            unique.add(short)
            result = tables.decide(e.prior, short, options)
            if counts["several"] == 0:
                stream.write("\t".join(("row", "column", *result)) + "\n")
            counts["several"] += 1
            counts["starts"] += len(set(map(len, options))) > 1
            stream.write(
                "\t".join((str(e.row), str(e.column), *result.values())) + "\n"
            )
    print(split, counts, "distinct short", len(unique))


def read(split: str) -> Iterator[tuple[Index, Selection]]:
    """Read predictions by coordinate, with masks preserved as strings."""
    with (WORK / f"{split}.positions").open(encoding="utf-8") as stream:
        first, second, *keys = stream.readline().split()
        if (first, second) != ("row", "column") or len(keys) != len(set(keys)):
            raise ValueError("Unexpected header")
        for line in stream:
            row, col, *values = line.split()
            yield (int(row), int(col)), dict(zip(keys, values, strict=True))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=("prepare", "dev", "test"))
    arg = parser.parse_args().part
    if arg == "prepare":
        split_labels()
    else:
        run(arg)
