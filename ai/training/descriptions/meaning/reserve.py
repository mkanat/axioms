"""Measure use in the fifth set of articles after issuing every association."""

from __future__ import annotations

import argparse
import csv
import struct
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.meaning.discover import EXTRA, build, run
from ai.training.descriptions.meaning.prepare import WORK
from ai.training.descriptions.meaning.replay import (
    EXPOSURE,
    STATS,
    picks,
    stream,
    words,
)

if TYPE_CHECKING:
    from collections.abc import Iterable
    from pathlib import Path

    from ai.training.descriptions.meaning.replay import Phrase

type Pair = tuple[tuple[int, ...], tuple[int, ...]]
type Book = dict[Pair, tuple[int, ...]]
type Results = dict[Pair, Report]
type Counts = dict[str, int | str]

USAGE = struct.Struct("<27I")
MAIN = "p3.fraction"
DIRECT = "p1.fraction"


class Report(NamedTuple):
    """Keep separate evidence for discovering a pair and for testing it."""

    aligned: int
    other: int
    x: int
    y: int
    anchor: int
    shape: int
    both: int
    findings: Phrase
    evidence: Phrase
    strict: bool

    @property
    def present(self) -> int:
        """Count joint page presentations with or without an alignment."""
        return self.aligned + self.other


def load(root: Path) -> dict[str, Book]:
    """Read ballot files only, never the held-out short descriptions."""
    names = [f"p{i}.{k}" for i in (1, 3) for k in ("fraction", *EXTRA)]
    names.append("p2.fraction")
    return {k: picks(root / k) for k in names}


def strict_pair(a: str, b: str) -> bool:
    """Require four letters on both sides and no common run of three."""
    return min(len(a), len(b)) >= 4 and not any(
        a[i : i + 3] in b for i in range(len(a) - 2)
    )


def outcomes(root: Path, books: dict[str, Book]) -> Results:
    """Join every selected pair with an independent exposure record."""
    wanted = {p for book in books.values() for p in book}
    ids = {w for pair in wanted for seq in pair for w in seq}
    with (root / "words").open(encoding="utf-8") as f:
        names = {i: s.strip() for i, s in enumerate(f) if i in ids}
    found: Results = {}
    for rec, earlier, docs in zip(
        stream(root / "p3", STATS),
        stream(root / "p3.f", EXPOSURE),
        stream(root / "usage", USAGE),
        strict=True,
    ):
        pair = words(rec[:3]), words(rec[3:6])
        if pair not in wanted:
            continue
        a, b = ("".join(names[w] for w in part) for part in pair)
        r = Report(
            docs[0],
            docs[1],
            docs[2],
            docs[3],
            docs[4],
            docs[5],
            docs[6],
            docs[11:],
            earlier,
            strict_pair(a, b),
        )
        if not (
            r.findings[rec[9]] == docs[7]
            and r.present <= min(r.x, r.y)
            and r.both <= min(r.shape, r.anchor) <= r.aligned
        ):
            raise ValueError((pair, r))
        found[pair] = r
    if len(found) != len(wanted):
        raise ValueError("Missing associations")
    return found


def tsv(path: Path, records: list[Counts]) -> None:
    """Publish integer counts for each comparison."""
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(
            f, list(records[0]), delimiter="\t", lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(records)


def score(name: str, subset: str, book: Book, results: Results) -> Counts:
    """Ask whether the same associations occupy observed and new positions."""
    groups: dict[tuple[int, ...], list[Pair]] = defaultdict(list)
    counts = Counter[str]()
    for key, trait in book.items():
        r = results[key]
        k = trait[3]
        for label, n in (
            ("with_x", r.x),
            ("with_y", r.y),
            ("together", r.present),
            ("aligned", r.aligned),
            ("fresh_anchor", r.anchor),
            ("fresh_shape", r.shape),
            ("fresh_both", r.both),
            ("same", r.findings[k]),
            ("opposite_x", r.findings[k ^ 4]),
            ("opposite_y", r.findings[k ^ 8]),
            ("opposite_both", r.findings[k ^ 12]),
        ):
            counts[label] += n > 0
            counts[label + "_articles"] += n
        groups[(len(key[0]), len(key[1]), trait[0].bit_length())].append(key)
    # Average over every displacement supplied by another pair with the
    # same widths and the same power-of-two band for supporting articles.
    comparisons = 0
    hit = pages = 0
    expected = mean = 0.0
    for keys in groups.values():
        if len(keys) < 2:
            continue
        kfreq = Counter(book[pair][3] for pair in keys)
        for pair in keys:
            comparisons += 1
            q = book[pair][3]
            a = results[pair].findings
            pages += a[q]
            hit += a[q] > 0
            expected += (
                sum(n * (a[k] > 0) for k, n in kfreq.items()) - int(a[q] > 0)
            ) / (len(keys) - 1)
            mean += (sum(n * a[k] for k, n in kfreq.items()) - a[q]) / (len(keys) - 1)
    return {
        "method": name,
        "scope": subset,
        "pairs": len(book),
        **counts,
        "rotation_n": comparisons,
        "actual": hit,
        "expected": f"{expected:.5f}",
        "actual_articles": pages,
        "expected_articles": f"{mean:.5f}",
    }


def scopes(
    method: str, book: Book, books: dict[str, Book], results: Results
) -> Iterable[tuple[str, Book]]:
    """Identify hypotheses requiring at least one changed anchor."""
    yield "all", book
    yield "strict", {k: r for k, r in book.items() if results[k].strict}
    yield "longer", {k: r for k, r in book.items() if max(map(len, k)) > 1}
    if method != MAIN:
        return
    controls = books[DIRECT]
    extra = {k: r for k, r in book.items() if k not in controls}
    yield "new", extra
    yield "new_strict", {k: r for k, r in extra.items() if results[k].strict}
    yield "lost", {k: r for k, r in controls.items() if k not in book}
    yield "second_only", {k: r for k, r in extra.items() if k in books["p2.fraction"]}
    yield (
        "third_only",
        {k: r for k, r in extra.items() if k not in books["p2.fraction"]},
    )


def questions(book: Book, side: int) -> dict[tuple[Phrase, int], Pair]:
    """Index reciprocal choices by the known string and other interval width."""
    table = {(p[side], len(p[1 - side])): p for p in book}
    if len(table) != len(book):
        raise ValueError("Multiple winners for the same question")
    return table


def paired(
    method: str, left: Book, right: Book, side: int, results: Results
) -> list[Counts]:
    """Compare alternative consequences on exactly the same lexical questions."""
    a = questions(left, side)
    b = questions(right, side)
    shared = a.keys() & b.keys()
    cases = [(a[k], b[k]) for k in sorted(shared) if a[k] != b[k]]
    out = []
    for name in ("different", "strict", "joint_matched", "stronger_anywhere"):
        counts = Counter[str]()
        for ours, theirs in cases:
            p = results[ours]
            q = results[theirs]
            if name == "strict" and not (p.strict and q.strict):
                continue
            if name == "joint_matched" and max(p.evidence[2], q.evidence[2]) > 2 * min(
                p.evidence[2], q.evidence[2]
            ):
                continue
            if name == "stronger_anywhere" and q.evidence[2] * sum(
                p.evidence[:2]
            ) <= p.evidence[2] * sum(q.evidence[:2]):
                continue
            exposed = p.x if not side else p.y
            if exposed != (q.x if not side else q.y):
                raise ValueError("Wrong common endpoint")
            counts["cases"] += 1
            counts["exposed"] += exposed > 0
            counts["exposure_pages"] += exposed
            for label, u, v in (
                ("present", p.present, q.present),
                ("aligned", p.aligned, q.aligned),
                ("fresh", p.anchor, q.anchor),
                ("same", p.findings[left[ours][3]], q.findings[right[theirs][3]]),
            ):
                counts[label + "_gain"] += u > 0 and not v
                counts[label + "_loss"] += v > 0 and not u
                counts[label + "_both"] += u > 0 and v > 0
                counts[label + "_ours"] += u
                counts[label + "_other"] += v
        if counts:
            out.append(
                {
                    "alternative": method,
                    "given": "y" if side else "x",
                    "scope": name,
                    "shared": len(shared),
                    **counts,
                }
            )
    return out


def evaluate(root: Path) -> None:
    """Join the published choices only after all exposure counts have been made."""
    books = load(root)
    results = outcomes(root, books)
    scores = [
        score(name, scope, selected, results)
        for name, book in books.items()
        for scope, selected in scopes(name, book, books, results)
        if selected
    ]
    comparisons = [
        case
        for name, book in books.items()
        if name != MAIN
        for side in (0, 1)
        if not (side and name.endswith(".oneway"))
        for case in paired(name, books[MAIN], book, side, results)
    ]
    tsv(root / "position.tsv", scores)
    if comparisons:
        tsv(root / "rivals.tsv", comparisons)


def measure(root: Path) -> None:
    """Visit only the reserve articles and issue aggregate counts."""
    run(build("align", root.parent), root, root, 4)
    run(build("counts", root.parent), root, root / "p3", 3, 3, root / "reserve.f")
    run(build("reserve", root.parent), root)
    evaluate(root)


def main() -> None:
    """Select the independent reserve corresponding to each source."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", choices=("dev", "train"))
    parser.add_argument("--reuse", action="store_true")
    args = parser.parse_args()
    if args.reuse:
        evaluate(WORK / args.source)
    else:
        measure(WORK / args.source)


if __name__ == "__main__":
    main()
