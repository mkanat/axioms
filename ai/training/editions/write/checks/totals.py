"""Sum the check tables and cross-check Strong against the main study."""

from __future__ import annotations

import csv
from collections import Counter, defaultdict
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterator

HERE = Path(__file__).parent / "results"
STUDY = HERE.parent.parent / "results"
RUNS = ("dev", "test", "test-words")


def tables(name: str) -> Iterator[tuple[str, str, dict[str, int]]]:
    """Accept restart's separate placement table and keep unscored cells absent."""
    names: list[str] = []
    for line in (HERE / f"{name}.txt").read_text(encoding="utf-8").splitlines():
        key, task, *values = line.split()
        if not names or (key, task) == ("origin", "state"):
            names = values
        else:
            fields = {k: int(v) for k, v in zip(names, values, strict=True) if v != "-"}
            yield key, task, fields


def measurements(label: str, filenames: list[str]) -> None:
    """Report one pooled set of counts per file and opening type."""
    totals: defaultdict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    columns: list[str] = []
    for name in filenames:
        for split, _, row in tables(name):
            if not columns:
                columns.extend(row)
            if list(row) != columns:
                raise ValueError("Inconsistent measurements")
            totals[(name, split)].update(row)
    print(label, "scope", *columns)
    for (file, group), total in totals.items():
        print(file, group, *(total[k] for k in columns))


def baseline(name: str) -> dict[tuple[str, str], tuple[int, int]]:
    """Read denominators and ordinary hits from the independently scored files."""
    expected: dict[tuple[str, str], tuple[int, int]] = {}
    totals: dict[str, dict[str, str]] = {}
    path = STUDY / (name.replace("-", ".") + ".tsv")
    with path.open(encoding="utf-8") as stream:
        for row in csv.DictReader(stream, delimiter="\t"):
            d = row["pair"]
            if row["method"] == "available":
                totals[d] = row
            elif row["method"] == "strong":
                for panel, key in (
                    ("all", "six"),
                    ("at6", "at6"),
                    ("whole_at6", "full"),
                    ("clear", "clear"),
                ):
                    expected[(d, panel)] = (int(totals[d][key]), int(row[key]))
    if name in {"dev", "test"}:
        with (STUDY / f"{name}.start.tsv").open(encoding="utf-8") as stream:
            for row in csv.DictReader(stream, delimiter="\t"):
                if row["method"] == "strong" and row["cut"] == "0":
                    expected[(row["direction"], "start")] = (
                        int(row["enough"]),
                        int(row["six"]),
                    )
    return expected


def restarts(name: str) -> None:
    """Compare paired outcomes and count separate directions with each net sign."""
    expected = baseline(name)
    totals: defaultdict[str, Counter[str]] = defaultdict(Counter)
    for key, panel, row in tables(f"{name}-restart"):
        if key == "origin":
            continue
        group = "books" if key == "book" else panel
        if (key, panel) in expected and expected.pop((key, panel)) != (
            row["total"],
            row["normal"],
        ):
            raise ValueError(f"Mismatch on {name} {key} {panel}")
        for gain in [k for k in row if k.endswith("_gain")]:
            who = gain.removesuffix("_gain")
            change = row[gain] - row[who + "_loss"]
            row.update({who + "_up": int(change > 0), who + "_down": int(change < 0)})
        totals[group].update(row)
    if expected:
        raise ValueError("Missing ordinary scores")
    print("split panel policy opportunities base exact gains losses up down")
    for panel, c in totals.items():
        for who in ("once", "each", "units", "back", "recover", "split"):
            if who + "_gain" not in c:
                continue
            n = c["normal"]
            if who == "split":
                n += c["units_gain"] - c["units_loss"]
            yes, no = c[who + "_gain"], c[who + "_loss"]
            print(
                name,
                panel,
                who,
                c["total"],
                n,
                n + yes - no,
                yes,
                no,
                c[who + "_up"],
                c[who + "_down"],
            )


if __name__ == "__main__":
    measurements(
        "recount",
        [f"{scope}-sample" for scope in RUNS]
        + [f"{scope}-start" for scope in ("dev", "test", "probes")]
        + ["dev-complete", "test-complete"],
    )
    measurements("sites", [f"{scope}-sites" for scope in (*RUNS, "probes")])
    for task in RUNS:
        restarts(task)
