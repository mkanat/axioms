"""Test the sign variants against independent intervals and unchanged open prefixes."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.corpus.articles.lookup import Articles
from ai.training.initials.collect import sign
from ai.training.initials.realign.inverse import reverse
from ai.training.initials.realign.learn import HALVES
from ai.training.initials.realign.paths import WORK, markers, portion
from ai.training.initials.realign.signs.compare import DEST, HEADER, METHODS, MODES
from ai.training.initials.realign.transfer.build import DEST as TRANSFER
from ai.training.initials.realign.transfer.predict import HEADER as OPEN_HEADER
from ai.training.initials.score import Comparison

if TYPE_CHECKING:
    from ai.training.initials.realign.grid import Selection
    from ai.training.initials.realign.transfer.build import Keys


FINDINGS = (
    ("separate", "merged"),
    ("separate", "case"),
    ("separate", "lower"),
    ("separate", "upper"),
    ("lower", "case"),
    ("merged", "case"),
    ("other_separate", "other_merged"),
    ("other_separate", "other_case"),
)
type Channels = dict[tuple[int, str, str], int]


class Totals:
    """Keep paired differences on common references, clustered by short spelling."""

    def __init__(
        self, methods: tuple[str, ...], contrasts: tuple[tuple[str, str], ...]
    ) -> None:
        """Accumulate all hits and count different choices, gains and losses."""
        self.methods = methods
        self.contrasts = contrasts
        self.n: Counter[str] = Counter()
        self.hit: dict[str, Counter[str]] = defaultdict(Counter)
        self.pairs: dict[tuple[str, str, str], Comparison] = defaultdict(Comparison)

    def add(self, groups: list[str], s: str, answers: Selection, expected: str) -> None:
        """Record the same baseline when an extension is absent."""
        for g in groups:
            self.n[g] += 1
            self.hit[g].update(m for m in self.methods if answers[m] == expected)
            for a, b in self.contrasts:
                if answers[a] != answers[b]:
                    self.pairs[(g, a, b)].add(s, answers[a], answers[b], expected)

    def report(self) -> None:
        """Print exact hits first, then changed-spelling balances."""
        print("group n", *self.methods)
        for g, n in sorted(self.n.items()):
            print(g, n, *(self.hit[g][k] for k in self.methods))
        print(
            "group method against changed won lost net labels+ labels0_changed labels- omit_min omit_max"
        )
        for (g, a, b), counts in sorted(self.pairs.items()):
            print(g, a, b, *counts.totals())


def witnesses() -> Channels:
    """Use a single quarter at a time for literal delimiters, retaining the case."""
    pages = Articles("train")
    table: Channels = {}
    with (WORK / "witnesses" / "train.marked").open(encoding="utf-8") as f:
        for line in f:
            row, _, channel, s, name = line.removesuffix("\n").split("\t")
            fold = portion(pages.by_row(int(row)).page)
            key = fold, s, name
            table[key] = table.get(key, 0) | (1 if channel == "reverse" else 2)
    return table


class Queries:
    """Separate sources, reported names and start references by entire articles."""

    def __init__(self, labels: Channels) -> None:
        """Discover each complete marked name only in the assigned witness quarter."""
        self.labels = labels
        self.omitted = markers()
        self.first: dict[str, set[Keys]] = defaultdict(set)
        self.total = Totals(METHODS, FINDINGS)
        self.conflict: Counter[str] = Counter()
        self.n = 0

    def classify(self, k: int, s: str, group: str, name: str) -> list[str]:
        """Describe a marked reference without consulting proposed choices."""
        tags = [group, group + "." + str(k)]
        first = name.split(maxsplit=1)[0]
        tags.append(group + (".order" if first == "Order" else ".elsewhere"))
        if first in self.omitted[HALVES[1 - k // 2]] and sign(first) == "U":
            tags.append(group + ".marked_upper")
        key = s, name.casefold()
        if key not in self.first[group]:
            tags.append(group + ".first")
            self.first[group].add(key)
        return tags

    def add(self, d: Selection) -> None:
        """Accept one width only, matching the exact S and the full literal L."""
        k = int(d["fold"])
        s = d["short"]
        if k != portion(d["page"]):
            raise ValueError("Wrong article role")
        words = d["prior"].split()
        widths = set(map(len, d["masks"].split()))
        self.n += 1
        names = {n: " ".join(words[-n:]) for n in widths}
        evidence = {
            n: self.labels.get((k ^ 1, s, name), 0) for n, name in names.items()
        }
        chosen = {m: str(len(d[m])) for m in METHODS}
        for channel, flag in (("reverse", 1), ("start", 2)):
            valid = [n for n, b in evidence.items() if b & flag]
            if len(valid) == 1:
                n = valid[0]
                tags = self.classify(k, s, channel, names[n])
                self.total.add(tags, s, chosen, str(n))
            elif valid:
                self.conflict[channel] += 1

    def run(self) -> None:
        """Visit all ambiguous queries and emit the two independent comparisons."""
        with (DEST / "positions.tsv").open(encoding="utf-8") as f:
            if tuple(f.readline().split()) != HEADER or len(set(HEADER)) != len(HEADER):
                raise ValueError("Unexpected positions")
            for line in f:
                self.add(
                    dict(zip(HEADER, line.removesuffix("\n").split("\t"), strict=True))
                )
        print("ambiguous starts", self.n, "conflicting", sorted(self.conflict.items()))
        self.total.report()


def book() -> dict[Keys, Selection]:
    """Read the sealed source-side names only."""
    names = {}
    with (DEST / "extensions.tsv").open(encoding="utf-8") as f:
        if tuple(f.readline().split()) != ("source", "short", *MODES):
            raise ValueError("Unexpected continuation columns")
        for line in f:
            group, s, *values = line.removesuffix("\n").split("\t")
            names[(group, s)] = dict(zip(MODES, values, strict=True))
    return names


def writing() -> None:
    """Compare all extension decisions on the same previously inspected openings."""
    source = book()
    references = {(r, c): name for r, c, _, name in reverse("train")}
    total = Totals(MODES, tuple((m, "merged") for m in MODES if m != "merged"))
    with (
        (TRANSFER / "outputs.tsv").open(encoding="utf-8") as outputs,
        (TRANSFER / "right.tsv").open(encoding="utf-8") as truth,
    ):
        if tuple(outputs.readline().split()) != OPEN_HEADER:
            raise ValueError("Unexpected earlier writer header")
        absent = dict.fromkeys(MODES, "")
        for line, right in zip(outputs, truth, strict=True):
            d = dict(zip(OPEN_HEADER, line.removesuffix("\n").split("\t"), strict=True))
            r, c, _, actual = right.removesuffix("\n").split("\t")
            s = d["short"]
            values = source.get((d["source"], s), absent)
            if values["merged"] != d["cross"] or (r, c) != (d["row"], d["column"]):
                raise ValueError("Unmatched writer")
            pair = {
                m: " ".join(v.split()[:2]) if v else d["vote_pair"]
                for m, v in values.items()
            }
            total.add(["pair"], s, pair, actual)
            total.add(["full"], s, values, references.get((int(r), int(c)), "\0"))
            total.add(
                ["attempts"], s, {m: "y" if v else "n" for m, v in values.items()}, "y"
            )
    if total.hit["pair"]["merged"] != 112125 or total.hit["full"]["merged"] != 2401:
        raise ValueError("Baseline failed to reproduce")
    total.report()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("read", "write"))
    if parser.parse_args().stage == "read":
        Queries(witnesses()).run()
    else:
        writing()
