"""Reconcile masked judgments without treating two readers as independent pages."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from hashlib import sha256
from typing import TYPE_CHECKING

from ai.training.revisions.continuation.packets import MAIN
from ai.training.revisions.continuation.prepare import ROOT

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

type Row = dict[str, str]
type Totals = dict[tuple[str, str, str], Counter[str]]
type Rated = tuple[Row, Row]
AXES = ("flow", "continuity", "choice")
LABELS = {"A", "B", "T", "U"}


def read_table(path: Path) -> list[Row]:
    """Treat every word in the input as data, including double quotes."""
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))


def by_item(path: Path, n: int) -> dict[str, Row]:
    """Ensure every visible trial was completed exactly once."""
    rows = read_table(path)
    seen = {row["item"]: row for row in rows}
    if len(rows) != n or set(seen) != {str(i) for i in range(1, n + 1)}:
        raise ValueError(f"{path} has missing or duplicated trials")
    return seen


def reader(folder: Path, index: int, n: int) -> tuple[dict[str, Row], dict[str, Row]]:
    """Reject tampered prompts and invalid preference codes."""
    file = folder / str(index) / "input.tsv"
    expected = (folder / f"reader{index}.sha256").read_text(encoding="ascii").strip()
    if sha256(file.read_bytes()).hexdigest() != expected:
        raise ValueError(f"Modified packet for reader {index}")
    questions = by_item(file, n)
    answers = by_item(file.with_name("answers.tsv"), n)
    for number, row in answers.items():
        if (
            tuple(row) != ("item", *AXES, "reason")
            or not row["reason"]
            or len(row["reason"]) > 120
        ):
            raise ValueError(f"Check format for reader {index} item {number}")
        if any(row[field] not in LABELS for field in AXES):
            raise ValueError(f"Invalid preference for reader {index} item {number}")
    return questions, answers


def verify(left: Row, right: Row, truth: Row) -> None:
    """Check that the same source appears with exactly opposite presentation."""
    if (left["old"], left["visible"], left["A"], left["B"]) != (
        right["old"],
        right["visible"],
        right["B"],
        right["A"],
    ):
        raise ValueError("Readers saw different alternatives")
    if (left["A"] == left["B"]) != bool(int(truth["equal"])):
        raise ValueError("Equal answer mismatch")


def classes(key: Row) -> Iterator[str]:
    """Keep calibration separate, even when a writer also matched the author."""
    group = key["group"]
    yield group
    if group in MAIN:
        yield "writers"
        yield "actual18_" + key["actual18"]
        yield "actual6_" + key["actual6"]
    else:
        yield "calibration"
        yield "identical" if key["equal"] == "1" else "distinct"


def canonical(choice: str, side: str) -> str:
    """Translate side preference to the named comparison, preserving uncertainty."""
    if choice in {"T", "U"}:
        return choice
    return "preferred" if choice == side else "control"


def count(totals: Totals, key: Row, ratings: Rated) -> None:
    """Score each reader, then keep paired agreement counts for that same item."""
    for axis in AXES:
        a, b = ratings[0][axis], ratings[1][axis]
        x = canonical(a, key["first"])
        y = canonical(b, "B" if key["first"] == "A" else "A")
        for category in classes(key):
            for i, label, vote in (("1", x, a), ("2", y, b)):
                item = totals[(category, axis, i)]
                item.update(["n", label])
                if vote in {"A", "B"}:
                    item[vote] += 1
            agreement = totals[(category, axis, "pair")]
            agreement.update(
                n=1, same=int(x == y), opposed=int({x, y} == {"preferred", "control"})
            )
            if x == y:
                agreement[x] += 1


def write_results(path: Path, totals: Totals) -> None:
    """Keep per-reader choices, half-credit scores and agreements separate."""
    with path.open("w", encoding="ascii", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(
            [
                "group",
                "axis",
                "reader",
                "n",
                "preferred",
                "control",
                "ties",
                "unsure",
                "A",
                "B",
                "same",
                "opposed",
                "credit",
            ]
        )
        for key, row in sorted(totals.items()):
            both = key[2] == "pair"
            equal, unknown = row["T"], row["U"]
            target = row["same"] if both else row["n"]
            if row["preferred"] + row["control"] + equal + unknown != target:
                raise ValueError("Inconsistent reply counts")
            writer.writerow(
                [
                    *key,
                    row["n"],
                    row["preferred"],
                    row["control"],
                    equal,
                    unknown,
                    row["A"],
                    row["B"],
                    row["same"],
                    row["opposed"],
                    ""
                    if both
                    else f"{(row['preferred'] + (equal + unknown) / 2) / target:.6f}",
                ]
            )


def verified_key(folder: Path) -> list[Row]:
    """Ensure bijective item and page assignments and a stable comparison key."""
    key = folder / "key.tsv"
    expected = (folder / "key.sha256").read_text(encoding="ascii").strip()
    if sha256(key.read_bytes()).hexdigest() != expected:
        raise ValueError("Comparison key changed")
    labels = read_table(key)
    if not labels or len({row["page"] for row in labels}) != len(labels):
        raise ValueError("Missing or duplicated pages")
    for name in ("reader1", "reader2"):
        if {row[name] for row in labels} != {str(i) for i in range(1, len(labels) + 1)}:
            raise ValueError("Incomplete item order")
    if any(row["first"] not in {"A", "B"} for row in labels):
        raise ValueError("Invalid principal side")
    return labels


def report(folder: Path) -> None:
    """Join by the concealed question key only after both readers finished."""
    labels = verified_key(folder / "blind")
    prompts1, first = reader(folder / "blind", 1, len(labels))
    prompts2, second = reader(folder / "blind", 2, len(labels))
    totals: Totals = defaultdict(Counter)
    with (folder / "results" / "readings.tsv").open(
        "w", encoding="utf-8", newline=""
    ) as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(
            [*labels[0], *(f"{k}_{r}" for r in (1, 2) for k in (*AXES, "reason"))]
        )
        for key in labels:
            a, b = key["reader1"], key["reader2"]
            verify(prompts1[a], prompts2[b], key)
            ratings = first[a], second[b]
            count(totals, key, ratings)
            writer.writerow(
                [*key.values(), *(r[k] for r in ratings for k in (*AXES, "reason"))]
            )
    write_results(folder / "results" / "preferences.tsv", totals)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", choices=("dev", "test", "pilot"), default="test")
    split = parser.parse_args().split
    report(ROOT / ("pilot/dev" if split == "pilot" else split))
