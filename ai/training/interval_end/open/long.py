"""Audit every gain and loss through six actual tokens independently of the bit masks."""

from __future__ import annotations

import argparse
from itertools import groupby
from operator import itemgetter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.bridges.prefix.index import HERE
from ai.training.completion.index import Index
from ai.training.interval_end.open.audit import rows
from ai.training.interval_end.open.scan import DEST, HEADER, PANELS, RECORD
from ai.training.interval_end.population import document
from ai.training.interval_end.traces import encode

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.interval_end.population import Document

type Coordinate = tuple[int, int]
type Change = dict[str, str]
RULES = ("joint", "combined")
DEPTHS = (2, 3, 6)


class Checks(NamedTuple):
    """Every changed decision can affect at most six overlapping prompts."""

    active: dict[tuple[str, int, int], Change]
    prompts: set[Coordinate]
    local: dict[Coordinate, int]


def prepare(doc: Document, changes: Iterator[Change], path: Path) -> Checks:
    """Read Local directly from the ledger only at relevant coordinates."""
    active: dict[tuple[str, int, int], Change] = {}
    prompts: set[Coordinate] = set()
    for item in changes:
        if item["rule"] not in RULES:
            continue
        row, p = int(item["row"]), int(item["p"])
        active[(item["rule"], row, p)] = item
        for j in range(max(4, p - 5), min(len(doc.rows[row]) - 6, p) + 1):
            if doc.alphabetic[row][j - 1] and doc.rows[row][j - 1] > 0:
                prompts.add((row, j))
    wanted = {(r, j + k) for r, j in prompts for k in range(6)}
    direct = {}
    binary = path.read_bytes()
    i = 0
    while i < len(binary):
        line, j, _, local, _, extra, _ = HEADER.unpack_from(binary, i)
        if (line, j) in wanted:
            direct[(line, j)] = local
        i += HEADER.size + (RECORD.size if extra else 0)
    if set(direct) != wanted:
        raise ValueError("Missing baseline")
    return Checks(active, prompts, direct)


def changed(checks: Checks, rule: str, row: int, p: int) -> tuple[list[int], int]:
    """Apply the sparse proposals to the same six positions."""
    result = []
    first = -1
    for j in range(p, p + 6):
        q = checks.active.get((rule, row, j))
        result.append(int(q["written"]) if q else checks.local[(row, j)])
        if q and first < 0:
            first = j
    return result, first


def differences(tab: Index, doc: Document, checks: Checks) -> Iterator[list[int | str]]:
    """Keep the complete reference and test whether the Masses occur in B."""
    for row, p in sorted(checks.prompts):
        line = doc.rows[row]
        reference = line[p : p + 6]
        base = [checks.local[(row, j)] for j in range(p, p + 6)]
        for rule in RULES:
            written, at = changed(checks, rule, row, p)
            if at < 0:
                continue
            first = checks.active[(rule, row, at)]
            central = len(doc.rows) <= 10 * row < 9 * len(doc.rows)
            for k in DEPTHS:
                gain = written[:k] == reference[:k]
                if (base[:k] == reference[:k]) == gain:
                    continue
                yield [
                    rule,
                    doc.name,
                    row,
                    p,
                    k,
                    int(central),
                    int(gain),
                    at,
                    int(first["age"]),
                    int(tab.contains(reference[:k])),
                    int(tab.contains(line[p - 1 : p + k])),
                    int(tab.contains(line[max(0, p - 10) : p + k])),
                    encode(reference[:k]),
                ]


def totals(results: list[Change], item: Change, k: int) -> None:
    """Distinguish new outputs from new uses of familiar outputs."""
    applicable = [
        r
        for r in results
        if r["rule"] == item["rule"]
        and r["depth"] == str(k)
        and (item["group"] == "word/full" or r["middle"] == "1")
    ]
    gains = [s for s in applicable if s["gain"] == "1"]
    loss = len(applicable) - len(gains)
    if (len(gains), loss) != (int(item[f"gain{k}"]), int(item[f"loss{k}"])):
        raise ValueError("Independent horizon disagreement")
    print(
        item["group"],
        item["rule"],
        k,
        "gains",
        len(gains),
        "losses",
        loss,
        "new",
        sum(s["seen"] == "0" for s in gains),
        "new with x",
        sum(s["with_x"] == "0" for s in gains),
        "new with prompt",
        sum(s["context"] == "0" for s in gains),
        "unique",
        len({s["tokens"] for s in gains}),
        "books",
        len({s["book"] for s in gains}),
    )


def audit(panel: str) -> None:
    """Require agreement with all multi-token gains and losses in the complete census."""
    tab = Index(HERE)
    directory = DEST / panel
    with (directory / "paths.tsv").open("w", encoding="utf-8") as out:
        print(
            "rule",
            "book",
            "row",
            "p",
            "depth",
            "middle",
            "gain",
            "first",
            "age",
            "seen",
            "with_x",
            "context",
            "tokens",
            sep="\t",
            file=out,
        )
        for book, changes in groupby(rows(panel, "events"), key=itemgetter("book")):
            doc = document(tab, book)
            evidence = prepare(doc, changes, directory / (book + ".bin"))
            for record in differences(tab, doc, evidence):
                print(*record, sep="\t", file=out)
    results = list(rows(panel, "paths"))
    for item in rows(panel, "complete"):
        if (
            item["group"] not in {"word/full", "word/middle"}
            or item["rule"] not in RULES
        ):
            continue
        for k in DEPTHS:
            totals(results, item, k)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("panel", choices=("dev", *PANELS))
    audit(cli.parse_args().panel)
