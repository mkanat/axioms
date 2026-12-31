"""Compact aggregate reports for inspection without the article indices."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, NamedTuple, TypedDict

from ai.training.parallel.articles.origins import OUT

if TYPE_CHECKING:
    from pathlib import Path

DEST = OUT / "results"


class Section(TypedDict):
    """Separate totals by article, paragraph, target length and comparison."""

    pages: int
    rows: int
    hits: dict[str, dict[str, int]]
    pairs: dict[str, dict[str, int | float]]


class Results(NamedTuple):
    """Load only aggregate results with no source text or identifiers."""

    split: str
    groups: dict[str, Section]
    issued: dict[str, dict[str, int]]

    @classmethod
    def read(cls, split: str) -> Results:
        """Require both the main report and the supplementary accuracy check."""
        groups = json.loads((OUT / f"{split}.report.json").read_text(encoding="utf-8"))
        issued = json.loads((OUT / f"{split}.issued.json").read_text(encoding="utf-8"))
        return cls(split, groups, issued)


def counts(data: list[Results], path: Path) -> None:
    """Give each measurement an explicit denominator even within a target subset."""
    totals = data[0].groups["screened"]["hits"]
    rules = tuple(
        dict.fromkeys(k for group in totals.values() for k in group if k != "requests")
    )
    with path.open("w", encoding="utf-8") as f:
        print(
            "split",
            "group",
            "group_pages",
            "group_rows",
            "measure",
            "requests",
            *rules,
            sep="\t",
            file=f,
        )
        for record in data:
            for label, section in record.groups.items():
                for measure, values in section["hits"].items():
                    if set(values) != set(totals[measure]):
                        raise ValueError("Inconsistent rule set")
                    answers = [values.get(name, "NA") for name in rules]
                    print(
                        record.split,
                        label,
                        section["pages"],
                        section["rows"],
                        measure,
                        values["requests"],
                        *answers,
                        sep="\t",
                        file=f,
                    )


def comparisons(data: list[Results], path: Path) -> None:
    """Keep paired differences on the screen and its main sensitivity checks."""
    groups = (
        "all",
        "screened",
        "first",
        "strict",
        "lower12",
        "six_text",
        "novel",
        "new_whole",
        "long",
    )
    fields = (
        "different",
        "wins",
        "losses",
        "net",
        "winning_pages",
        "losing_pages",
        "minus_ten",
        "minus_best",
        "mean_change",
    )
    with path.open("w", encoding="utf-8") as f:
        print(
            "split", "group", "measure", "method", "control", *fields, sep="\t", file=f
        )
        for record in data:
            for group in groups:
                for k, v in record.groups[group]["pairs"].items():
                    print(
                        record.split,
                        group,
                        *k.split(),
                        *(v[x] for x in fields),
                        sep="\t",
                        file=f,
                    )


def suggestions(data: list[Results], path: Path) -> None:
    """Count all new suggestions together with how many exactly recovered targets."""
    fields = tuple(data[0].issued["agreement"])
    with path.open("w", encoding="utf-8") as f:
        print("split", "method", *fields, sep="\t", file=f)
        for record in data:
            for method, v in record.issued.items():
                print(record.split, method, *(v[x] for x in fields), sep="\t", file=f)


def build() -> None:
    """Write reproducible tab-separated summaries into the study's scratch area."""
    data = [Results.read(split) for split in ("dev", "test")]
    DEST.mkdir(exist_ok=True, parents=True)
    counts(data, DEST / "counts.tsv")
    comparisons(data, DEST / "pairs.tsv")
    suggestions(data, DEST / "issued.tsv")


if __name__ == "__main__":
    build()
