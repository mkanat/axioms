"""Test two independently completed reports for each fresh lexical contrast."""

from __future__ import annotations

import argparse
from collections import Counter
from fractions import Fraction
from typing import TYPE_CHECKING, NamedTuple

from ai.training.parallel.align import tokenize
from ai.training.parallel.revision.blocks import examples, project, rank
from ai.training.parallel.revision.contrast.reading import (
    GRADES,
    HERE,
    digest,
    items,
)
from ai.training.parallel.revision.later.controls import Archive
from ai.training.parallel.revision.signals import locate

if TYPE_CHECKING:
    from ai.training.parallel.align import Row
    from ai.training.parallel.revision.contrast.reading import (
        Item,
    )

CORPORA = ("pg1m", "pg10m", "pg100m", "pg1000m", "pg19", "tatoeba")
type Scores = dict[str, Fraction]


def prompt(t: Item, new: int) -> str:
    """Expose the earlier observations and only one of the two new wordings."""
    rows = [
        f"The tag is Valo. {t.line(0)} The entry reads Mino for Valo.",
        f"The tag is Kera. {t.line(1)} The entry reads Reno for Kera.",
    ]
    if digest("order" + t.sentence)[0] < "8":
        rows.reverse()
    return " ".join([*rows, f"The tag is Zoro. {t.line(new)} The entry reads"])


class Answer(NamedTuple):
    """Record both proposed continuations and the margin favoring the first."""

    first: Row
    second: Row
    margins: Scores


def complete(text: str, archive: Archive) -> Answer:
    """Recover the requested reports and align the changing Mass in this prompt."""
    x, y = examples(text)
    if rank(x)["whole"] != rank(y)["whole"]:
        raise ValueError("Expected a tied comparison")
    (s,) = locate(x, y)
    visible = set(archive.index.encode(tokenize(text)))
    left = archive.links(s.first, s.new, visible)
    right = archive.links(s.second, s.new, visible)
    margins = {k: v - right[k] for k, v in left.items()}
    margins["first"] = Fraction(1)
    margins["last"] = Fraction(-1)
    margins["tied"] = Fraction()
    return Answer(project(x, separate=False), project(y, separate=False), margins)


def grade(a: Answer, expected: Row) -> Scores:
    """Orient margins toward the correct report after both completions exist."""
    if a.first == expected != a.second:
        return a.margins
    if a.first != expected == a.second:
        return {k: -v for k, v in a.margins.items()}
    raise ValueError("The two-way report format broke")


class Pair(NamedTuple):
    """Both independent margins with a resolution for exactly zero."""

    item: Item
    c: Scores
    d: Scores


def test(t: Item, archive: Archive) -> Pair:
    """Check both offered endings and compare against the author's assignment."""
    a, b = (complete(prompt(t, i), archive) for i in (2, 3))
    m, n = tokenize("Mino for Zoro."), tokenize("Reno for Zoro.")
    if (a.first, a.second) != (b.first, b.second) or {m, n} != {a.first, a.second}:
        raise ValueError(t.name)
    return Pair(t, grade(a, m), grade(b, n))


def credit(diff: Fraction) -> float:
    """Divide the credit for a tied choice."""
    return 0.5 if not diff else float(diff > 0)


def report(label: str, data: list[Pair], rules: list[str]) -> None:
    """Keep paired decisions separate from two-at-once matching."""
    print(label, len(data), "pairs")
    print("rule singles both reversed same one_or_more_ties joint_assignment")
    for rule in rules:
        values = [(s.c[rule], s.d[rule]) for s in data]
        print(
            rule,
            sum(credit(x) + credit(y) for x, y in values),
            sum(x > 0 and y > 0 for x, y in values),
            sum(x < 0 and y < 0 for x, y in values),
            sum(x * y < 0 for x, y in values),
            sum(x * y == 0 for x, y in values),
            sum(credit(x + y) for x, y in values),
        )


def audit(data: list[Pair]) -> None:
    """Check spelling overlap, reader agreement, author grouping and direction."""
    words = [w for p in data for w in p.item.words]
    prior = set((HERE / "earlier.txt").read_text().split())
    print(
        "types",
        len(set(words)),
        "repeated types",
        sum(v > 1 for v in Counter(words).values()),
        "prior",
        len(set(words) & prior),
    )
    report("all", data, list(data[0].c))
    subset = []
    seen: set[str] = set()
    for p in sorted(data, key=lambda e: digest("keep" + e.item.name)):
        if not seen.intersection(p.item.words):
            subset.append(p)
            seen.update(p.item.words)
    main = ["all", "unordered", "reverse"]
    report("disjoint", subset, main)
    if GRADES.exists():
        judgments = dict(line.split("\t") for line in GRADES.read_text().splitlines())
        report("readers", [p for p in data if judgments[p.item.name] == "FF"], main)
    for name in sorted({p.item.name[:-2] for p in data}):
        report(name, [p for p in data if p.item.name[:-2] == name], main)
    print(
        "paired success (signed, pooled)",
        Counter(
            (
                p.c["all"] > 0 and p.d["all"] > 0,
                p.c["unordered"] > 0 and p.d["unordered"] > 0,
            )
            for p in data
        ),
    )


def main() -> None:
    """Show independent completions before computing the matched results."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus", choices=CORPORA, default="pg19")
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    archive = Archive(args.corpus)
    data = []
    for t in items():
        p = test(t, archive)
        data.append(p)
        if args.details:
            counts = [archive.index.frequency(w) for w in archive.index.encode(t.words)]
            print(
                t.name,
                *t.words,
                *counts,
                *(
                    f"{float(q[k]):.6f}"
                    for k in ("all", "unordered")
                    for q in (p.c, p.d)
                ),
            )
    audit(data)


if __name__ == "__main__":
    main()
