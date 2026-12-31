"""Reassemble drafts and compare *all* still-aligned decisions to separate batch runs."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import mapped
from ai.training.prose.free.continue_text import writers
from ai.training.prose.free.metrics import LIMIT
from ai.training.prose.free.sample import GROUPS, pairs, read
from ai.training.prose.free.score import Score, check, load
from ai.training.prose.run import home

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.free.continue_text import Writer
    from ai.training.prose.free.metrics import Result
    from ai.training.prose.live.names import Words

MISSING = 2**32 - 1


class Trace(NamedTuple):
    """One public decision, before committing the indicated number of tokens."""

    start: int
    offset: int
    count: int
    proposed: Words


def steps(path: Path) -> Iterator[Trace]:
    """Select the fields necessary to verify the text."""
    with path.open(encoding="ascii") as f:
        for line in f:
            n, k, _, _, _, _, _, count, answer = line.rstrip("\n").split("\t")
            yield Trace(int(n), int(k), int(count), tuple(map(int, answer.split())))


def decode(values: Words) -> Words:
    """Interpret padded records, including the first End."""
    if values == (MISSING,) * 6:
        return ()
    if len(values) != 6 or MISSING in values:
        raise ValueError("Invalid record")
    if 0 in values:
        k = values.index(0)
        if any(values[k:]):
            raise ValueError("Reply extends past End")
        return values[: k + 1]
    return values


def verify_step(t: Trace, offset: int, w: Writer, result: Result) -> None:
    """Every saved word must have been offered. Count a stop at the proper turn."""
    n = min(LIMIT - offset, w.stride, len(t.proposed))
    if (
        offset != t.offset
        or n != t.count
        or len(t.proposed) > 6
        or 0 in t.proposed[:-1]
    ):
        raise ValueError(("Bad stride or proposal", w.name, t))
    if result.through[offset : offset + n] != t.proposed[:n]:
        raise ValueError(("Bad text", w.name, t))
    if not n and (result.stop != "abstain" or offset != len(result.words)):
        raise ValueError(("Bad abstention", w.name, t))


class Check:
    """Gather requests in order to read each independently saved ledger just once."""

    def __init__(self, base: Path, split: str, *, pilot: bool) -> None:
        """Locate the original row offsets and unchanged training decisions."""
        self.data = Score(base, split)
        self.split = split
        self.methods = writers(pilot=pilot)
        tree = base / "prose"
        self.folder = tree / "free" / split
        self.prior = memoryview(mapped(tree / "combined" / f"{split}.prior")).cast("I")
        history = base.parent / "history" / "pilot" if pilot else tree / "history"
        lit = "short" if pilot else "strong"
        self.paths = {
            "literal1": tree / "literal" / f"{split}.{lit}_next",
            "literal6": tree / "literal" / f"{split}.{lit}_six",
            "history1": history / f"{split}.change",
            "history6": history / f"{split}.sixchange",
            "combined1": tree / "combined" / f"{split}.next",
            "combined6": tree / "combined" / f"{split}.six",
        }
        self.stats: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
        self.pending: dict[str, dict[int, Words]] = defaultdict(dict)

    def gather(self, folder: Path, w: Writer) -> None:
        """Check all off-path writing and save every comparison possible on path."""
        key = {
            "alone6": "combined6",
            "whole1": "combined6",
            "column6": "combined1",
        }.get(w.name, w.name)
        record = self.pending[key]
        totals = self.stats[(folder.name, w.name)]
        trace = steps(folder / f"{w.name}.steps.tsv")
        for q, (n, d) in zip(
            read(folder / "openings.tsv"), load(folder, w.name), strict=True
        ):
            if q.n != n:
                raise ValueError("Different opening")
            p = self.data.starts[q.row] + q.cut
            first = not q.row or self.data.pages[q.row - 1] != q.page
            supplied = first or not w.omit_previous
            a = 0
            while True:
                t = next(trace)
                if t.start != n:
                    raise ValueError("Different log")
                verify_step(t, a, w, d)
                totals["decisions"] += 1
                if supplied and d.words[:a] == tuple(self.data.words[p : p + a]):
                    if record.setdefault(n + a, t.proposed) != t.proposed:
                        raise ValueError(("Nonrepeatable", n, a, w))
                    totals["later" if a else "first"] += 1
                a += t.count
                if not t.count or (a == len(d.through) and d.stop != "abstain"):
                    break
                if a > len(d.through):
                    raise ValueError("Missing stop")
            totals["drafts"] += 1
        if next(trace, None) is not None:
            raise ValueError("Surplus decisions")

    def finish(self) -> None:
        """Prove equality of each aligned live answer to its prewritten ballot."""
        for key, turns in self.pending.items():
            if key in self.paths:
                for n, block in pairs(self.paths[key]):
                    if n in turns and decode(block) != turns.pop(n):
                        raise ValueError(("Different overlay", key, n, block))
            for n in sorted(turns):
                start = 19 * n + (6 if key.endswith("1") else 0)
                answer = decode(tuple(self.prior[start : start + 6]))
                if turns[n] != answer:
                    raise ValueError(("Different default", key, n, turns[n], answer))
        with (self.folder / "checked.tsv").open("w", encoding="ascii", newline="") as f:
            out = csv.writer(f, delimiter="\t", lineterminator="\n")
            names = ("drafts", "decisions", "first", "later")
            out.writerow(("sample", "writer", *names))
            for k, c in sorted(self.stats.items()):
                out.writerow((*k, *(c[x] for x in names)))
            print(sum(self.stats.values(), Counter()))

    def run(self) -> None:
        """Bind the comparison to the same immutable drafts as the report."""
        for group in GROUPS:
            folder = self.folder / group
            check(folder)
            for w in self.methods:
                self.gather(folder, w)
        self.finish()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("Only dev for pilot")
    Check(home(pilot=args.pilot), args.split, pilot=args.pilot).run()
