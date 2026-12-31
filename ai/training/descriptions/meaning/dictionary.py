"""Inspect the small correspondence dictionary, or recover it from the ledgers."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.descriptions.meaning.lineage.history import read_history
from ai.training.descriptions.meaning.prepare import HERE, WORK
from ai.training.descriptions.meaning.write.effects import records
from ai.training.descriptions.meaning.write.score import text_table

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.descriptions.meaning.write.effects import Trace
    from ai.training.descriptions.meaning.write.score import Table

PUBLISHED = HERE / "results" / "dictionary.tsv"


def make(root: Path) -> None:
    """Keep every final choice, with discovery and independent uses separate."""
    history = read_history(root)
    table: Table = []
    prior = records(root / "edges.tsv")
    reserve = records(root / "usage.tsv")
    for a, b in zip(prior, reserve, strict=True):
        key = a["source"], a["target"]
        if key != (b["source"], b["target"]):
            raise ValueError("Order of the ledgers differs")
        if a["chosen"] != "1":
            continue
        item = history.pop(key)
        pairs = (("pass", "first"), ("pages", "pages"), ("dx", "dx"), ("dy", "dy"))
        if any(a[x] != item.data[y] for x, y in pairs):
            raise ValueError("Unexpected prior evidence")
        table.append(
            {
                "x": key[0],
                "y": key[1],
                "dx": a["dx"],
                "dy": a["dy"],
                "first": a["pass"],
                "strict": int(item.strict),
                **{
                    k: a[k]
                    for k in (
                        "pages",
                        "origins",
                        "positions",
                        "pages_x",
                        "pages_y",
                        "joint",
                        "same_pages",
                        "same_origins",
                    )
                },
                **{k: item.data[k] for k in ("literal", "changed", "separate")},
                "needs_change": 1 - item.number("keep_direct"),
                **{
                    "r_" + k: b[k]
                    for k in (
                        "offered_x",
                        "offered_y",
                        "aligned",
                        "unaligned",
                        "match",
                        "fresh_anchor",
                        "fresh_shape",
                        "fresh_both",
                    )
                },
            }
        )
    if not table or history:
        raise ValueError("Unmatched election decisions")
    table.sort(key=lambda r: (str(r["x"]), str(r["y"])))
    text_table(root / "dictionary.tsv", table)
    print(len(table), "final choices in", root / "dictionary.tsv")


def arrange(phrase: str, shift: int) -> str:
    """Place the common Mass K at the correct distance from the near end."""
    if not shift:
        raise ValueError("Overlapping positions")
    ends = ("[K]", phrase) if shift > 0 else (phrase, "[K]")
    return " ".join([ends[0], *(["_"] * (abs(shift) - 1)), ends[1]])


def find(side: str, query: str, path: Path = PUBLISHED) -> Iterator[Trace]:
    """Find whole interval spellings in either direction, keeping all widths."""
    if side not in {"x", "y"}:
        raise ValueError("Use x for prose or y for descriptions")
    match = " ".join(query.casefold().split())
    for row in records(path):
        if row[side] == match:
            yield row


def display(row: Trace) -> None:
    """Describe both displacement and the support available to check the choice."""
    print(arrange(row["x"], int(row["dx"])), " ↔ ", arrange(row["y"], int(row["dy"])))
    n = int(row["pages_x"]) + int(row["pages_y"])
    print(
        f"  Elected at step {row['first']}. "
        f"At these positions {row['same_pages']} articles over {row['same_origins']} origins."
    )
    print(
        f"  Discovery fraction {row['same_pages']}/{n}. "
        f"In R these positions recur on {row['r_match']} articles."
    )


def main() -> None:
    """Use only the published table for queries, with no corpus reconstruction."""
    parser = argparse.ArgumentParser(description=__doc__)
    tasks = parser.add_subparsers(dest="step", required=True)
    build = tasks.add_parser(
        "make", help="Rebuild the release in the scratch directory"
    )
    build.add_argument("source", choices=("train", "dev"))
    query = tasks.add_parser("find", help="Show the elected alternatives for a phrase")
    query.add_argument("side", choices=("x", "y"))
    query.add_argument("words", nargs="+")
    query.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.step == "make":
        make(WORK / args.source)
        return
    path = WORK / "dev/dictionary.tsv" if args.pilot else PUBLISHED
    words: list[str] = args.words
    entries = list(find(args.side, " ".join(words), path))
    for row in entries:
        display(row)
    if not entries:
        print("No elected correspondence with this complete spelling on that side.")


if __name__ == "__main__":
    main()
