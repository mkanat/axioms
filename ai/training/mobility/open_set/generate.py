"""Enumerate four-position intersections and extend observed fillers by Mobility."""

from __future__ import annotations

from collections import defaultdict
from functools import cache
from hashlib import sha256
from pathlib import Path
from typing import NamedTuple

BASE = Path("tmp/symbols")
WORK = Path("tmp/openmob")
HERE = Path(__file__).parent
D = (-2, -1, 1, 2)
type Frame = tuple[str, str]


def digest(s: str) -> str:
    """Deterministic ordering independent of evaluation."""
    return sha256(s.encode()).hexdigest()


class Gap(NamedTuple):
    """One original row. Only origins are available to the learner."""

    doc: str
    half: str
    i: int
    tokens: list[str]
    origins: tuple[str, ...]


@cache
def gaps() -> dict[int, Gap]:
    """Retain the original Brown gap numbers."""
    lines = (BASE / "brown/test.tsv").read_text().splitlines()
    docs = sorted({s.split("\t")[0] for s in lines}, key=digest)
    out = {}
    for k, s in enumerate(lines):
        doc, _, pos, line = s.split("\t")
        i = int(pos)
        w = line.split()
        if 2 <= i < len(w) - 2:
            out[k] = Gap(
                doc,
                "ab"[docs.index(doc) % 2],
                i,
                w,
                tuple(w[i + d].casefold() for d in D),
            )
    return out


def agreement(frames: list[set[str]], direct: set[str]) -> int:
    """Count shared contexts once each, stopping at the final band."""
    n = 0
    for occupants in frames:
        if not direct.isdisjoint(occupants):
            n += 1
            if n == 5:
                break
    return n


class Matrix:
    """A signed column index and distinct surrounding frames."""

    def __init__(self) -> None:
        """Restrict the column index to visible origins only."""
        self.cols: dict[tuple[int, str], set[str]] = defaultdict(set)
        self.need = {
            (d, b) for g in gaps().values() for d, b in zip(D, g.origins, strict=True)
        }
        self.targets = {g.origins[1:3] for g in gaps().values()}
        self.windows = {g.origins for g in gaps().values()}
        self.frames: dict[Frame, set[str]] = defaultdict(set)
        self.support: dict[tuple[Frame, str], set[str]] = defaultdict(set)
        self.whole: dict[tuple[str, ...], set[str]] = defaultdict(set)
        self.words: set[str] = set()

    def add(self, doc: str, row: list[str]) -> None:
        """Accumulate relationships within one supplied row."""
        for i, x in enumerate(row):
            if not x.isalpha():
                continue
            self.words.add(x)
            for d in D:
                if 0 <= i + d < len(row) and (d, row[i + d]) in self.need:
                    self.cols[(d, row[i + d])].add(x)
            if 0 < i < len(row) - 1:
                f = (row[i - 1], row[i + 1])
                self.frames[f].add(x)
                if f in self.targets:
                    self.support[(f, x)].add(doc)
            if 2 <= i < len(row) - 2:
                o = (row[i - 2], row[i - 1], row[i + 1], row[i + 2])
                if o in self.windows:
                    self.whole[o].add(x)

    def export(self, label: str) -> None:
        """Invert shared frames only, prioritizing common frames for early stopping."""
        shared: dict[str, list[set[str]]] = defaultdict(list)
        for ws in sorted(self.frames.values(), key=len, reverse=True):
            if len(ws) < 2:
                break
            for w in ws:
                shared[w].append(ws)
        with (WORK / (label + ".tsv")).open("w", encoding="utf-8") as out:
            for k, g in gaps().items():
                pool = set.intersection(
                    *(self.cols[(d, b)] for d, b in zip(D, g.origins, strict=True))
                )
                f = (g.origins[1], g.origins[2])
                direct = pool & self.frames.get(f, set())
                for w in sorted(pool):
                    n = len(self.support.get((f, w), ()))
                    a = agreement(shared[w], direct) if direct and not n else -1
                    print(
                        k,
                        w,
                        n,
                        a,
                        int(w in self.whole.get(g.origins, set())),
                        sep="\t",
                        file=out,
                    )


def run(corpus: str, levels: list[tuple[str, int]]) -> None:
    """Stop at row boundaries and exclude identical test rows."""
    excluded = {tuple(t.casefold() for t in g.tokens) for g in gaps().values()}
    model = Matrix()
    docs = set()
    total = skip = 0
    with (
        (BASE / corpus / "train.txt").open() as text,
        (BASE / corpus / "train.ids").open() as ids,
    ):
        for s, name in zip(text, ids, strict=True):
            row = s.casefold().split()
            if tuple(row) in excluded:
                skip += 1
                continue
            doc = name.strip()
            docs.add(doc)
            model.add(doc, row)
            total += sum(t.isalpha() for t in row)
            if total >= levels[0][1]:
                label, _ = levels.pop(0)
                print(label, total, len(docs), len(model.words), skip, flush=True)
                model.export(label)
                if not levels:
                    return
    if len(levels) != 1 or corpus != "brown":
        raise ValueError("Insufficient data")
    print(levels[0][0], total, len(docs), len(model.words), skip, flush=True)
    model.export(levels[0][0])


if __name__ == "__main__":
    WORK.mkdir(exist_ok=True, parents=True)
    run("brown", [("b35", 35069), ("b175", 175345), ("brown", 10**9)])
    run("pg19", [("p1", 10**6), ("p5", 5 * 10**6)])
