"""Test the transfer of distinctive positions to unseen wordings."""

from __future__ import annotations

import argparse
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT, Index
from ai.training.interiors.run import sample
from ai.training.parallel.align import tokenize
from ai.training.parallel.revision.blocks import examples, project
from ai.training.parallel.revision.choose import overlap
from ai.training.parallel.revision.confirm.reader import (
    AUTHORS,
    GRADES,
    HERE,
    items,
    prompt,
)
from ai.training.parallel.revision.contrast.ranges import unique
from ai.training.parallel.revision.contrast.reading import digest
from ai.training.parallel.revision.contrast.run import (
    CORPORA,
    Answer,
    Pair,
    grade,
    report,
)
from ai.training.parallel.revision.later.controls import pool
from ai.training.parallel.revision.signals import locate, shared

if TYPE_CHECKING:
    from ai.training.parallel.revision.contrast.run import Scores
    from ai.training.parallel.revision.later.controls import Events


def estimate(x: Events, y: Events, z: Events) -> Fraction:
    """Compare how much of each distinctive set also occurs with the new Mass."""
    return unique(x, y, z)[0] - unique(y, x, z)[0]


def flatten(x: Events, *, sign: bool) -> Events:
    """Remove distance, or pool both directions at each absolute distance."""
    result: Events = Counter()
    for (i, w), n in x.items():
        offset = ((i > 0) - (i < 0)) if sign else abs(i)
        result[(offset, w)] += n
    return result


def compare(x: Events, y: Events, z: Events) -> Scores:
    """Pair the comparisons before checking the intended ending."""
    raw = x, y, z
    near = [Counter({k: v for k, v in a.items() if abs(k[0]) == 1}) for a in raw]
    first, second, last = near
    p, q, r = map(pool, near)
    a, b, c = map(pool, raw)
    x1, y1, z1 = (Counter(t.keys()) for t in raw)
    return {
        "distinct": estimate(x, y, z),
        "immediate_pooled": shared(p, r) - shared(q, r),
        "immediate_signed": shared(first, last) - shared(second, last),
        "wide_signed": shared(x, z) - shared(y, z),
        "wide_pooled": shared(a, c) - shared(b, c),
        "distance": estimate(*(flatten(t, sign=False) for t in raw)),
        "side": estimate(*(flatten(t, sign=True) for t in raw)),
        "immediate": estimate(first, second, last),
        "all": unique(x, Counter(), z)[0] - unique(y, Counter(), z)[0],
        "raw": Fraction(
            len((x.keys() - y.keys()) & z.keys())
            - len((y.keys() - x.keys()) & z.keys())
        ),
        "count": unique(x, y, z)[1] - unique(y, x, z)[1],
        "uniform": shared(x1, z1) - shared(y1, z1),
    }


class Book:
    """Read the same positions under alternative exposure limits."""

    def __init__(
        self, index: Index, cap: int = 20000, *, chronology: bool = False
    ) -> None:
        """Zero cap includes every occurrence. Always stop on the row marker."""

        @lru_cache(maxsize=4)
        def table(word: str) -> Events:
            full = index.witnesses([index.ids.get(word, -1)], 1)
            selected = sorted(full) if chronology else full
            rows = sample(selected, cap) if cap else iter(selected)
            result: Events = Counter()
            for i in rows:
                for d in (-1, 1):
                    w = index.text[i + d]
                    result[(d, w)] += 1
                    if w:
                        result[(2 * d, index.text[i + 2 * d])] += 1
            return result

        self.table = table

    def write(self, text: str) -> Answer:
        """Receive one independent prompt, returning two projections and margins."""
        first, second = examples(text)
        (s,) = locate(first, second)
        margins = compare(*(self.table(w) for w in s))
        margins["letters"] = overlap(s.first, s.new) - overlap(s.second, s.new)
        return Answer(
            project(first, separate=False), project(second, separate=False), margins
        )


def paired(data: list[Pair], rule: str) -> Counter[tuple[bool, bool]]:
    """Count how often just one of the comparisons is right twice."""
    return Counter(
        (p.c["distinct"] > 0 and p.d["distinct"] > 0, p.c[rule] > 0 and p.d[rule] > 0)
        for p in data
    )


def show(name: str, data: list[Pair]) -> None:
    """Give raw scores before all subsets, retaining the clustering."""
    used = {w for p in data for w in p.item.words}
    print(
        "types",
        len(used),
        "prior",
        sorted(used.intersection((HERE / "earlier.txt").read_text().split())),
    )
    names = list(data[0].c)
    report(name, data, names)
    for rule in names[1:]:
        print("both correct (distinct, " + rule + ")", paired(data, rule))
    main = names[:2]
    for author in AUTHORS:
        subset = [p for p in data if p.item.name[:-2] == author]
        report(author, subset, main)
    if GRADES.exists():
        grades = dict(line.split() for line in GRADES.read_text().splitlines())
        report("readers", [p for p in data if grades[p.item.name] == "FF"], main)
    disjoint = []
    used.clear()
    for p in sorted(data, key=lambda v: digest("keep" + v.item.name)):
        if not used.intersection(p.item.words):
            used.update(p.item.words)
            disjoint.append(p)
    report("disjoint", disjoint, main)
    print("disjoint", paired(disjoint, main[1]))


def main() -> None:
    """Compare both completed endings on the new prompts."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus", choices=CORPORA, default="pg19")
    parser.add_argument("--cap", type=int, default=20000)
    parser.add_argument("--chronology", action="store_true")
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    idx = Index(ROOT / args.corpus / "index")
    archive = Book(idx, args.cap, chronology=args.chronology)
    results = []
    for t in items():
        a, b = (archive.write(prompt(t, i)) for i in (2, 3))
        m, n = tokenize("Mino for Zoro."), tokenize("Reno for Zoro.")
        if (a.first, a.second) != (b.first, b.second) or {m, n} != {a.first, a.second}:
            raise ValueError(t.name)
        c, d = grade(a, m), grade(b, n)
        if args.details:
            counts = [idx.frequency(code) for code in idx.encode(t.words)]
            print(
                t.name,
                *t.words,
                *counts,
                *(f"{key}={float(c[key]):.6g},{float(d[key]):.6g}" for key in c),
            )
        results.append(Pair(t, c, d))
    show(args.corpus, results)


if __name__ == "__main__":
    main()
