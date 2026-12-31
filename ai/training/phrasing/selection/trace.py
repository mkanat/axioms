"""Read first proposals and selections without downloading either source."""

from __future__ import annotations

import argparse
import csv
import io
from collections import Counter
from pathlib import Path

from ai.training.names.run import SOURCES
from ai.training.phrasing.descriptions.score import cases
from ai.training.phrasing.ordering.score import references
from ai.training.phrasing.score import Trial, tally
from ai.training.phrasing.selection.audit import by_subject
from ai.training.phrasing.selection.run import OUT, prompts
from ai.training.phrasing.selection.score import counts

HERE = Path(__file__).with_name("choices.tsv")
YEARS = {"structured": "2026", "encyclopedia": "2023"}


def generate() -> str:
    """Extract the two answers and the activation from the full evidence files."""
    columns = ["described", "ordered", "active"]
    output = io.StringIO()
    writer = csv.writer(output, delimiter="\t", lineterminator="\n")
    fields = [*columns, "ordinaryRow", "signedRow"]
    writer.writerow(["i", *(k + year for year in YEARS.values() for k in fields)])
    indexed = {}
    subjects = {}
    for name in YEARS:
        with (OUT / f"{name}.tsv").open(encoding="utf-8") as stream:
            indexed[name] = list(csv.DictReader(stream, delimiter="\t"))
        with (OUT / f"{name}-subjects.tsv").open(encoding="utf-8") as stream:
            subjects[name] = list(csv.DictReader(stream, delimiter="\t"))
    for i, p in enumerate(prompts()):
        values = []
        for source in YEARS:
            record = indexed[source][i]
            recovered = subjects[source][i]
            if (
                record["prompt"] != p
                or str(i) != record["i"]
                or str(i) != recovered["i"]
            ):
                raise ValueError("Different prompt or order")
            values.extend(record[k].partition("|")[0] for k in columns)
            values.extend([recovered["a"], recovered["b"]])
        writer.writerow([i, *values])
    return output.getvalue()


def read(source: str) -> list[Trial]:
    """Combine the visible answer keys with the saved proposals in prompt order."""
    with HERE.open(encoding="utf-8") as stream:
        records = list(csv.DictReader(stream, delimiter="\t"))
    key = [*cases("previous"), *cases("test"), *references("test")]
    result = []
    for i, (q, r) in enumerate(zip(key, records, strict=True)):
        year = YEARS[source]
        ordinary = r["described" + year]
        ordered = r["ordered" + year]
        flag = r["active" + year]
        a, b = int(r["ordinaryRow" + year]), int(r["signedRow" + year])
        same = a >= 0 and a == b
        if (b >= 0) != bool(ordered):
            raise ValueError("Subject availability disagrees")
        if r["i"] != str(i) or flag not in {"0", "1"} or (flag == "1" and not ordered):
            raise ValueError("Invalid row or missing choice")
        result.append(
            Trial(
                q,
                {
                    "described": ordinary,
                    "joint": ordinary,
                    "ordered": ordered,
                    "active": flag,
                    "available": ordered or ordinary,
                    "selected": ordered if flag == "1" else ordinary,
                    "row_only": ordered if same else ordinary,
                    "same_article": ordered if flag == "1" and same else ordinary,
                    "retained": str(int(flag == "1" and same)),
                },
            )
        )
    return result


def inspect(source: str, subjects: list[str]) -> None:
    """Report overall figures and optionally display individual continuations."""
    sample = read(source)
    print(YEARS[source], dict(counts(sample)))
    for mode in (
        "described",
        "ordered",
        "available",
        "selected",
        "row_only",
        "same_article",
    ):
        s = tally(sample, mode)
        print(mode, s["right"], "right,", s["pair"], "pairs,", s["all"], "all four")
    variable, average = by_subject(sample)
    print("subjects with variable activation", variable)
    print("permuted averages", {key: f"{float(v):.2f}" for key, v in average.items()})
    retained = Counter(t.question.group for t in sample if t.row["retained"] == "1")
    print("active on same row by group", dict(retained))
    if subjects:
        print(
            "prompt",
            "described",
            "ordered",
            "selected",
            "same_article",
            "reference",
            sep="\t",
        )
        for t in sample:
            if any(
                name.casefold() in t.question.prompt.casefold() for name in subjects
            ):
                print(
                    t.question.prompt,
                    t.first("described"),
                    t.first("ordered"),
                    t.first("selected"),
                    t.first("same_article"),
                    t.question.expected,
                    sep="\t",
                )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", choices=SOURCES, default="structured")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("subject", nargs="*")
    args = parser.parse_args()
    if args.check and HERE.read_text(encoding="utf-8") != generate():
        raise ValueError("Changed proposals or choices")
    inspect(args.source, args.subject)
