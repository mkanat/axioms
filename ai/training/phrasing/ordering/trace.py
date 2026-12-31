"""Verify and export just the selected placements from the frozen Structured run."""

from __future__ import annotations

import csv
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT, Index
from ai.training.phrasing.ordering.run import HERE, OUT
from ai.training.phrasing.score import saved

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.phrasing.score import Row


def selected(summary: list[Row], path: Path) -> dict[int, Row]:
    """Look up the lexical first answer even if several share the best rank."""
    result: dict[int, Row] = {}
    with path.open(encoding="utf-8") as stream:
        for row in csv.DictReader(stream, delimiter="\t"):
            i = int(row["i"])
            if row["name"] == summary[i]["ordered"].partition("|")[0]:
                if i in result or not row["ordered"]:
                    raise ValueError("Invalid saved candidate")
                result[i] = row
    return result


def check(
    table: Index, row: str, neighbor: str, positions: tuple[str, str], mass: str
) -> None:
    """Re-read the two Masses from the source article using the reported positions."""
    left, right = table.starts[int(row) : int(row) + 2]
    i = left + int(positions[0])
    j = i + int(positions[1])
    if (
        not left <= i < j < right - 1
        or table.words[table.text[i]] != neighbor
        or table.words[table.text[j]] != mass
    ):
        raise ValueError("Recorded placement did not occur")


def export() -> None:
    """Retain both local row numbers and the corresponding Wikipedia page IDs."""
    folder = ROOT / "structured"
    t = Index(folder / "index")
    summary = saved(OUT / "structured-test.tsv")
    details = selected(summary, OUT / "structured-test.rows")
    articles = {r["row"] for r in summary} | {v["row"] for v in details.values()}
    with (folder / "train.ids").open(encoding="utf-8") as stream:
        ids = {
            str(i): page.strip() for i, page in enumerate(stream) if str(i) in articles
        }
    with (HERE / "trace.tsv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(
            [
                "i",
                "subject",
                "row",
                "page",
                "cue",
                "first",
                "second",
                "direct",
                "reverse",
                "joint",
                "ordered",
                "answer_row",
                "answer_page",
                "word",
                "left",
                "offset",
                "right",
                "gap",
            ]
        )
        for i, r in enumerate(summary):
            answer = r["ordered"].partition("|")[0]
            extra = ["-"] * 7
            if answer:
                v = details[i]
                check(t, r["row"], r["first"], (v["left"], v["offset"]), v["word"])
                check(t, v["row"], r["second"], (v["right"], v["gap"]), v["word"])
                extra = [
                    v["row"],
                    ids[v["row"]],
                    v["word"],
                    v["left"],
                    v["offset"],
                    v["right"],
                    v["gap"],
                ]
            writer.writerow(
                [
                    i,
                    r["subject"],
                    r["row"],
                    ids.get(r["row"], ""),
                    r["cue"],
                    r["first"],
                    r["second"],
                    r["direct"],
                    r["reverse"],
                    r["joint"].partition("|")[0],
                    answer,
                    *extra,
                ]
            )
    print("checked", len(details), "pairs of placements")


if __name__ == "__main__":
    export()
