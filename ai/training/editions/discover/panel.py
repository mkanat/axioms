"""Expose the local evidence behind the blind reading and individual intervals."""

from __future__ import annotations

import argparse
import csv
from typing import TYPE_CHECKING

from ai.training.corpus.editions.lookup import DEST, rows
from ai.training.editions.discover.bridges import read
from ai.training.editions.discover.common import PRIMARY, lines, pair, project, source
from ai.training.editions.discover.measure import ids
from ai.training.editions.discover.multiple import support
from ai.training.editions.discover.occurrences import associations
from ai.training.editions.discover.reading import (
    ROOT,
    Alignment,
    cases,
    packets,
    score,
    show,
)
from ai.training.editions.discover.trace import Rule, importance

if TYPE_CHECKING:
    from ai.training.editions.discover.common import Words

TRAIN = ROOT / "train"
FOLDER = ROOT / "test" / "readings"


def panel() -> None:
    """Join the hashed response sheets to the frozen questions after judging."""
    data = list(rows("test", pair(PRIMARY)))
    items = cases("test")
    grouped = packets(items)
    votes = score(grouped, show("test", grouped, FOLDER))
    rule = Rule(
        "gap_either",
        read(TRAIN / "gap_either.words"),
        *importance(*source(TRAIN, PRIMARY)),
    )
    evidence = support(TRAIN / "first.counts", 6)
    print(
        "panel row book chapter verse x i y j z k votes_y votes_z support_y support_z weight best forced drop_ahead drop_equal plus_ahead plus_equal".replace(
            " ", "\t"
        )
    )
    with (FOLDER / "diagnostic.tsv").open(encoding="ascii") as f:
        for t, result in zip(items, csv.DictReader(f, delimiter="\t"), strict=True):
            ref = data[t.row].ref
            x, y = (
                project(data[t.row].text[name], "full", side)
                for side, name in enumerate(pair(PRIMARY))
            )
            a = Alignment(t.row, x, y, rule.compare(x, y), rule)
            if (
                int(result["row"]) != t.row
                or result["votes"] != votes[(t, 0)]
                or int(result["prior"]) != a.match.score
            ):
                raise ValueError("Mismatched reading")
            forced = a.force(t.source, t.other) if t.group == "competing" else "-"
            rival = evidence[(t.first, t.alternate)] if t.group == "competing" else "-"
            print(
                t.group,
                t.row,
                ref.book,
                ref.chapter,
                ref.verse,
                t.first,
                t.source,
                t.selected,
                t.chosen,
                t.alternate,
                t.other,
                votes[(t, 0)],
                votes[(t, 1)],
                evidence[(t.first, t.selected)],
                rival,
                min(rule.counts((t.first, t.selected))),
                a.match.score,
                forced,
                result["drop_ahead"],
                result["drop_equal"],
                result["plus_ahead"],
                result["plus_equal"],
                sep="\t",
            )


def interval(words: Words, left: int, right: int) -> str:
    """Include both origins in a short display of one side."""
    a = words[left] if left >= 0 else "Start"
    b = words[right] if right < len(words) else "End"
    return f"{a} [{' '.join(words[left + 1 : right])}] {b}"


def witnessed(x: str, y: str, a: Words, b: Words, *, edge: bool) -> bool:
    """Optionally require the exact distance from one of the two origins."""
    if not edge:
        return x in a and y in b
    return any(
        k == q or len(a) - k == len(b) - q
        for k, u in enumerate(a)
        if x == u
        for q, v in enumerate(b)
        if y == v
    )


def examples(x: str, y: str, stage: str, *, edge: bool) -> None:
    """List the first qualifying interval in each contributing training row pair."""
    data = list(rows("train", pair(PRIMARY)))
    a, b = source(TRAIN, PRIMARY)
    u, v = (
        ids(lines(DEST / f"train.{name}.txt", "full", 0), TRAIN / f"{name}.txt")
        for name in pair(PRIMARY)
    )
    print("row_a row_b ref_a ref_b left right".replace(" ", "\t"))
    for i, j, path in associations(TRAIN / (stage + ".rows")):
        first, second = a[i], b[j]
        if x in second or y in first or x not in first or y not in second:
            continue
        start_a = start_b = -1
        for end_a, end_b in (*path, (len(first), len(second))):
            if witnessed(
                x, y, first[start_a + 1 : end_a], second[start_b + 1 : end_b], edge=edge
            ):
                print(
                    i,
                    j,
                    data[u[i]].ref,
                    data[v[j]].ref,
                    interval(first, start_a, end_a),
                    interval(second, start_b, end_b),
                    sep="\t",
                )
                break
            start_a, start_b = end_a, end_b


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("word", nargs="*")
    parser.add_argument("--stage", choices=("first", "second"), default="first")
    parser.add_argument("--edge", action="store_true")
    args = parser.parse_args()
    if len(args.word) == 2:
        examples(args.word[0], args.word[1], args.stage, edge=args.edge)
    elif args.word:
        parser.error("Supply two spellings, or none for the panel")
    else:
        panel()
