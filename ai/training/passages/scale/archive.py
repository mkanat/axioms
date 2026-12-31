"""Check repeated scores and consolidate the result tables."""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.passages.scale.prepare import WORK

if TYPE_CHECKING:
    from collections.abc import Iterator

type Row = dict[str, str]
type Table = list[Row]
OUT = WORK / "tables"


def read(work: Path, name: str) -> Table:
    """Read the output from one evaluation."""
    with (work / f"{name}.tsv").open(encoding="utf-8") as file:
        return list(csv.DictReader(file, delimiter="\t"))


def compare(first: Row, second: Row, columns: str) -> None:
    """Require agreement between independent replays."""
    for key in columns.split():
        if first[key] != second[key]:
            raise ValueError(f"Discrepancy on {key}: {first} vs {second}")


def scopes(work: Path) -> Iterator[Row]:
    """Retain every size overall and the full-scale breakdowns."""
    groups = read(work, "groups")
    full = str(max(int(row["tokens"]) for row in groups))
    scope = {(r["task"], r["tokens"], r["scope"]): r for r in read(work, "scope")}
    ties = {(r["task"], r["group"], r["method"]): r for r in read(work, "ties")}
    original = {(r["tokens"], r["group"]): r for r in read(work, "direct-groups")}
    for row in groups:
        task, tokens, group = row["task"], row["tokens"], row["group"]
        if tokens != full and group not in {"all", "unseen", "unseen_visible"}:
            continue
        overall = group == "all"
        gated = tokens == full and group in {"all", "new", "repeat", "alternative"}
        for method in ("train", "document"):
            if overall and row[method] != scope[(task, tokens, method)]["credit"]:
                raise ValueError("Changed score during document control")
            if gated and row[method] != ties[(task, group, method)]["credit"]:
                raise ValueError("Changed score during tie comparison")
        for method in ("passage", "nested", "shuffled", "unrelated"):
            name = (
                f"document_{method}" if method in {"shuffled", "unrelated"} else method
            )
            row[name] = scope[(task, tokens, method)]["credit"] if overall else ""
        literal = original.get((tokens, group)) if task == "blank" else None
        if literal:
            compare(
                row,
                literal,
                "train recurring joint document agreement shuffled unrelated",
            )
            if overall:
                compare(row, literal, "passage nested")
        for method in ("frequency", "sets", "previous", "pooled"):
            row[method] = literal[method] if literal else ""
        for method in ("one_mass", "two_rows", "both"):
            row[method] = ties[(task, group, method)]["credit"] if gated else ""
        yield row


def steps(work: Path) -> Iterator[Row]:
    """Check every shorter construction and its shares before adding width three."""
    entries = {
        (r["positions"], r["rule"]): r
        for r in read(work, "steps")
        if r["group"] == "all"
    }
    interior = {(r["positions"], r["rule"]): r for r in read(work, "interior")}
    for row in read(work, "width"):
        key = row["positions"], row["rule"]
        strict = row["group"] == "inside"
        if row["width"] == "2":
            compare(
                row,
                (interior if strict else entries)[key],
                "n exact weighted macro_pp up equal down",
            )
        if strict:
            row["group"] = "interior"
        row["removed"] = interior[key]["removed"] if strict else ""
        yield row


def states(work: Path) -> Iterator[Row]:
    """Require the same terminations when continuing for twelve positions."""
    original = {r["rule"]: r for r in read(work, "stop")}
    for row in read(work, "states"):
        if row["width"] == "2" and row["limit"] == "6":
            compare(row, original[row["rule"]], "end empty cycle")
        yield row


def restricted(work: Path, groups: Table) -> Table:
    """Reconcile original scores before the strength-only change."""
    all_rows = {(r["task"], r["tokens"]): r for r in groups if r["group"] == "all"}
    rows = read(work, "strength")
    for row in rows:
        if row["group"] == "all":
            compare(
                row,
                all_rows[(row["task"], row["tokens"])],
                "n train document agreement",
            )
    return rows


def sensitivity(work: Path, strength: Table, results: Table) -> Table:
    """Check the baseline and the interior cuts shared by both studies."""
    full = max(int(r["tokens"]) for r in strength)
    totals = {
        r["task"]: r
        for r in strength
        if r["group"] == "all" and int(r["tokens"]) == full
    }
    interior = next(
        r
        for r in results
        if r["group"] == "interior"
        and r["positions"] == "1"
        and r["width"] == "2"
        and r["rule"] == "train"
    )
    rows = read(work, "sensitivity")
    for row in rows:
        if row["subset"] == "full":
            original = totals[row["task"]]
            compare(row, original, "n")
            if row["credit"] != original[row["method"]]:
                raise ValueError("Changed full-set credit")
        if row["subset"] == "interior" and row["task"] == "open":
            compare(row, interior, "n")
            if row["copied"] != interior["removed"]:
                raise ValueError("Different exclusions among the open cuts")
            if row["method"] == "train" and row["credit"] != interior["weighted"]:
                raise ValueError("Changed interior training credit")
    return rows


def locations(work: Path, groups: Table, checks: Table) -> Table:
    """Reconcile alphabetic open cuts before and after excluding copied spans."""
    alpha = next(r for r in groups if r["group"] == "alpha" and r["task"] == "open")
    strict = next(
        r for r in checks if r["task"] == "open" and r["subset"] == "interior"
    )
    rows = read(work, "location")
    for row in rows:
        if row["where"] == "all" and row["origins"] == "any":
            compare(row, alpha, "n")
            if row["method"] != "restricted" and row["credit"] != alpha[row["method"]]:
                raise ValueError("Changed alphabetic open credit")
        if (
            row["where"] == "middle"
            and row["origins"] == "alpha"
            and int(row["n"]) != int(strict["n"]) + int(strict["copied"])
        ):
            raise ValueError("Changed interior cuts")
    return rows


def collect(work: Path) -> dict[str, Table]:
    """Cross-check both follow-ups against all selected six-position matches."""
    results = list(steps(work))
    sources = read(work, "sources")
    conflicts = read(work, "conflicts")
    for row in results:
        if row["group"] == "all" and row["positions"] == "1":
            method = row["rule"] + "_" + row["width"]
            if sum(int(c[method]) for c in conflicts) != int(row["exact"]):
                raise ValueError("Changed first-position totals")
        if row["group"] == "all" and row["positions"] == "6":
            total = sum(
                item["width"] == row["width"]
                and row["rule"] in item["rules"].split(",")
                for item in sources
            )
            if total != int(row["exact"]):
                raise ValueError("Missing six-position hits")
    groups = list(scopes(work))
    strength = restricted(work, groups)
    checks = sensitivity(work, strength, results)
    return {
        "results": groups,
        "strength": strength,
        "sensitivity": checks,
        "location": locations(work, groups, checks),
        "paired": read(work, "contrasts"),
        "steps/results": results,
        "steps/states": list(states(work)),
        "steps/sources": sources,
        "steps/conflicts": conflicts,
    }


def archive(*, check: bool) -> None:
    """Write generated tables under tmp and optionally check published copies."""
    merged: dict[str, Table] = defaultdict(list)
    for corpus in ("wiki", "pg19"):
        for split in ("dev", "test"):
            for name, rows in collect(WORK / corpus / split).items():
                merged[name].extend(
                    {"source": corpus, "split": split, **r} for r in rows
                )
    for name, rows in merged.items():
        file = OUT / f"{name}.tsv"
        file.parent.mkdir(exist_ok=True, parents=True)
        with file.open("w", encoding="utf-8", newline="") as output:
            writer = csv.DictWriter(
                output, fieldnames=list(rows[0]), delimiter="\t", lineterminator="\n"
            )
            writer.writeheader()
            writer.writerows(
                {key: value or "-" for key, value in row.items()} for row in rows
            )
        print(file, len(rows))
        if (
            check
            and file.read_bytes()
            != (Path(__file__).parent / f"{name}.tsv").read_bytes()
        ):
            raise ValueError(f"Changed table {name}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    archive(check=parser.parse_args().check)
