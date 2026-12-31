"""Check source reuse and the amount of common evidence for the two markings."""

from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import replace
from statistics import median
from typing import TYPE_CHECKING

from ai.training.ambiguous.openings import openings, read
from ai.training.ambiguous.positions import anchored
from ai.training.ambiguous.run import together
from ai.training.ambiguous.score import displays, earlier_additions, interpret, rows
from ai.training.beyond.audit import audit
from ai.training.beyond.run import MINIMUM, Frame, Writer
from ai.training.completion.index import ROOT

if TYPE_CHECKING:
    from ai.training.ambiguous.openings import Opening, Scores
    from ai.training.beyond.score import Rows


def failure(writer: Writer, x: int, z: int, opening: str) -> None:
    """Locate attrition before the first noun-bearing piece can be paired."""
    words = tuple(writer.table.encode(opening.split()[:-1]))
    frame = Frame(
        words, writer.distinctive(words) | {x, z}, set(), mobile=True, align_first=False
    )
    window = writer.context(x)
    noun = sum(x in piece for piece in window.left)
    loose = writer.pieces(window, window.left, replace(frame, mobile=False), named=True)
    strict = writer.pieces(window, window.left, frame, named=True)
    print(
        "failed",
        writer.table.words[x],
        writer.table.words[z],
        "A",
        noun,
        "eligible cap 60",
        len(loose),
        "standalone cap 60",
        len(strict),
    )


def together_in_row(writer: Writer, pos: int, x: int, z: int) -> bool:
    """Look anywhere in a source paragraph, even outside the required window."""
    table = writer.table
    row = table.row(pos)
    a, b = table.starts[row : row + 2]
    words = table.text[a : b - 1]
    return x in words and z in words


def sources(writer: Writer, items: list[Opening], groups: Rows, grades: Scores) -> None:
    """Count selected source paragraphs that directly supply both words."""
    for arm, records in groups.items():
        counts: Counter[str] = Counter()
        for j, (item, r) in enumerate(zip(items, records, strict=True)):
            if not r.second:
                continue
            x, z = writer.table.encode((item.x, item.cue))
            sites = [int(k) for s in r.sites.split("/") for k in s.split(",")[:2]]
            a, b, c, d = [together_in_row(writer, p, x, z) for p in sites]
            counts["written"] += 1
            counts["A both"] += a
            counts["S1 either both"] += a or b
            counts["S2 neither both"] += not (c or d)
            counts["S2 one both"] += c != d
            counts["S2 both both"] += c and d
            if not (c or d):
                vote = interpret(item, items[j ^ 1], r.second, grades, later=True)
                counts["no joint row and " + vote.reading] += 1
        print(arm, "sources", dict(counts))


def positions(writer: Writer) -> None:
    """Audit joint rows, separate uses and failed anchored attempts."""
    items = openings()
    original = rows(items)
    extra = rows(items, positions=True)
    earlier = displays(items, original)
    fresh = displays(items, extra, earlier)
    grades = read("second", earlier["second"]) | read("extra-second", fresh["second"])
    sources(writer, items, {**original, **extra}, grades)
    counts: Counter[str] = Counter()
    for item, r in zip(items, extra["anchored"], strict=True):
        if r.first:
            counts["anchored first"] += 1
            continue
        x, z = writer.table.encode((item.x, item.cue))
        window = writer.context(x)
        joint = anchored(writer, window, z)
        if not joint:
            counts["no joint A"] += 1
            continue
        words = tuple(writer.table.encode(item.text.split()[:-1]))
        frame = Frame(
            words,
            writer.distinctive(words) | {x, z},
            set(),
            mobile=False,
            align_first=False,
        )
        if writer.pieces(window, joint, frame, named=True):
            counts["no compatible B"] += 1
        else:
            counts["no eligible joint A"] += 1
    print("anchored", dict(counts))
    complete = {
        r.first for g in (*extra.values(), *original.values()) for r in g if r.second
    }
    partial = {r.first for g in extra.values() for r in g if r.first and not r.second}
    print("extra unpaired first additions", len(partial - complete))
    audit(writer, extra)


def example() -> None:
    """Trace all four source paragraphs and independent uses of the bill example."""
    writer = Writer.open()
    table = writer.table
    books = [
        line.split()[1]
        for line in (ROOT / "pg19" / "books.tsv")
        .read_text(encoding="utf-8")
        .splitlines()
        if line.startswith("train")
    ]
    result = next(
        r for r in rows(openings(), positions=True)["switch"] if r.case == "af/04b"
    )
    print(result.display)
    x, z = table.encode((result.x, result.y))
    n, counts = together(writer, x, z)
    print(n, "joint rows")
    for origin, trail in zip((x, z), result.sites.split("/"), strict=True):
        sites = list(map(int, trail.split(",")))
        for site, other in zip(sites[:2], sites[2:], strict=True):
            row = table.row(site)
            a, b = table.starts[row : row + 2]
            distances = [
                site - p
                for p in range(max(site - 39, a), site)
                if table.text[p] == origin
            ]
            print(
                site,
                books[writer.book(site)],
                table.words[origin],
                distances,
                books[writer.book(other)],
            )
            print(
                " ".join(
                    table.words[u]
                    for u in table.text[max(a, site - 50) : min(site + 50, b - 1)]
                )
            )
    print(
        {
            w: counts[table.ids[w]]
            for w in ("house", "majority", "proceedings", "terminated")
        }
    )


def main(*, repeat: bool = False) -> None:
    """Count repeated openings, sparse origins and reuse after punctuation removal."""
    items = openings(repeat=repeat)
    groups = rows(items, repeat=repeat)
    writer = Writer.open()
    table = writer.table
    counts: Counter[str] = Counter()
    joint = []
    for item, r in zip(items, groups["together"], strict=True):
        x, z = table.encode((item.x, item.cue))
        if x <= 0 or z <= 0:
            counts["unknown"] += 1
            continue
        n, _ = together(writer, x, z)
        joint.append(n)
        counts["opening found"] += table.contains(table.encode(item.text.split()[:-1]))
        counts["rare noun"] += table.frequency(x) < MINIMUM
        counts["rare cue"] += table.frequency(z) < MINIMUM
        if not r.first:
            counts["missing S1"] += 1
            counts["rare among missing"] += table.frequency(x) < MINIMUM
            failure(writer, x, z, item.text)
    print(dict(counts))
    print(
        "nearby rows",
        min(joint),
        median(joint),
        max(joint),
        "fewer than two",
        sum(n < 2 for n in joint),
    )
    complete = {r.first for g in groups.values() for r in g if r.second}
    partial = {r.first for g in groups.values() for r in g if r.first and not r.second}
    print("extra unpaired first additions", len(partial - complete))
    if repeat:
        previous = earlier_additions()
        written = {
            s for g in groups.values() for r in g for s in (r.first, r.second) if s
        }
        print(
            "distinct additions repeated from first experiment",
            len(written & previous),
        )
    audit(writer, groups)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--positions", action="store_true")
    mode.add_argument("--repeat", action="store_true")
    mode.add_argument("--example", action="store_true")
    args = parser.parse_args()
    if args.example:
        example()
    elif args.positions:
        positions(Writer.open())
    else:
        main(repeat=args.repeat)
