"""Check that the published tables agree, without any training or evaluation data."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable

type Row = dict[str, int]
type Table = dict[str, Row]


def read(file: Path, *keys: str) -> Table:
    """Use only the published integer columns."""
    result: Table = {}
    with file.open(encoding="utf-8") as stream:
        rows = csv.DictReader(stream, delimiter=" " if file.suffix == ".txt" else "\t")
        for row in rows:
            key = ".".join(row.pop(k) for k in ("group", *keys))
            if key in result:
                raise ValueError(f"Duplicate row {key}")
            result[key] = {k: int(v) for k, v in row.items()}
    return result


def match(where: str, a: int, b: int) -> None:
    """Reject mismatches even with Python optimizations enabled."""
    if a != b:
        raise ValueError(f"{where} gives both {a} and {b}")


def partition(table: Table, total: str, parts: Iterable[str]) -> None:
    """Allow absent zero-sized rows, omit non-additive article counts."""
    target = table.get(total, {})
    others = [table.get(group, {}) for group in parts]
    cols = set(target).union(*others)
    for key in sorted(cols - {"pages", "up", "down", "majority_up", "majority_down"}):
        match(
            total + "." + key,
            target.get(key, 0),
            sum(row.get(key, 0) for row in others),
        )


def votes(folder: Path) -> Table:
    """Compare unrevised nominations and the complete scored result."""
    measure = read(folder / "measure.tsv")
    bench = read(folder / "bench.tsv")
    score = read(folder / "score.txt")
    clusters = read(folder / "clusters.tsv")
    partition(bench, "one.unrestricted", ["one.supported", "one.remaining"])
    partition(bench, "one.lead", ["one.rare", "one.minor", "one.major"])
    for end in ("issued", "clear", "new_output", "room_inside", "unknown"):
        partition(measure, "all." + end, ["longer." + end, "shorter." + end])
    for prefix in ("all", "longer", "shorter"):
        partition(
            measure,
            prefix + ".issued",
            [prefix + "." + label for label in ("X_only", "Y_only", "both", "neither")],
        )
        issued = measure[prefix + ".issued"]
        for name in ("article", "frame", "location", "source", "origin", "spelling"):
            row = clusters.get(prefix + "." + name, {})
            match(prefix + " changed", issued["changed6"], row.get("n", 0))
            for key in ("gain6", "loss6"):
                match(prefix + " " + name + " " + key, issued[key], row.get(key, 0))
    whole = score["all"]
    trials = bench["one.supported"], measure["all.issued"]
    for n in ("1", "6"):
        for name, key in (("win", "gain"), ("lose", "loss"), ("diff", "changed")):
            match(
                "combined " + name + n,
                whole[name + n],
                sum(row[key + n] for row in trials),
            )
        match(
            "paired " + n,
            whole["trial" + n] - whole["base" + n],
            whole["win" + n] - whole["lose" + n],
        )
    for key in ("n", "n6"):
        match("issued " + key, score["issued"][key], sum(row[key] for row in trials))
    return {
        "support": trials[0],
        "unrestricted": bench["one.unrestricted"],
        "added": trials[1],
        "confirmation": measure["longer.issued"],
        "proposal": measure["shorter.issued"],
    }


def labels(folder: Path, decisions: Table) -> None:
    """Check link coverage and overlapping groups against decisions."""
    positions = read(folder / "positions.tsv")
    names = read(folder / "references.tsv")
    aliases = read(folder / "aliases.tsv")
    for table in (positions, names, aliases):
        for end in {g.split(".", 1)[1] for g in table if not g.endswith("first")}:
            for whole, parts in (
                ("combined", ["support", "added"]),
                ("added", ["confirmation", "proposal"]),
                ("unrestricted", ["support", "confirmation", "declined"]),
            ):
                partition(
                    table, whole + "." + end, [part + "." + end for part in parts]
                )
    for key, row in decisions.items():
        counts = aliases[key + ".all"]
        for column in ("n", "X"):
            match(key + " " + column, counts[column], row[column])
    for key in {k.split(".", 1)[0] for k in aliases}:
        match(
            key + " labeled",
            aliases[key + ".all"]["labeled"],
            sum(
                aliases.get(key + "." + band, {}).get("n", 0)
                for band in ("direct", "elsewhere")
            ),
        )
        for region in ("D", "E6", "E24"):
            base = key + "." + region + "."
            partition(positions, base + "all", [base + "unequal", base + "equal"])
            partition(positions, base + "unequal", [base + "wider", base + "narrower"])
            pair = positions.get(base + "all", {})
            same = names.get(base + "all", {})
            match(base + "equal mass", pair.get("mass", 0), same.get("n", 0))
            match(
                base + "equal destinations", pair.get("both", 0), same.get("match", 0)
            )
        for criterion in ("all", "varied", "varied_clear", "varied_confirmed"):
            for whole, part in (("six", "E6"), ("all24", "E24")):
                partition(
                    names,
                    f"{key}.{whole}.{criterion}",
                    (f"{key}.{p}.{criterion}" for p in ("D", part)),
                )


def extension(folder: Path, decisions: Table) -> None:
    """Check the six-position stride and exact timing controls."""
    follow = read(folder / "follow.tsv", "rule", "length")
    survive = read(folder / "survive.tsv", "stride", "length")
    for key, row in follow.items():
        group, kind, rule, horizon = key.split(".")
        if rule.startswith("verify_") and group in {"all", "clear", "changed"}:
            shorter = follow[key.replace("verify_", "require_")]
            match(
                key + " timing",
                row["wait_gain"] - row["wait_loss"],
                row["correct"] - shorter["correct"],
            )
        if group == "all" and rule == "reopen":
            stride = survive[f"all.{kind}.6.{horizon}"]
            for col in (
                "denominator",
                "checked",
                "prior",
                "gain",
                "loss",
                "up",
                "down",
            ):
                match(key + " " + col, row[col], stride[col])
            match(key + " successes", row["correct"], stride["repeated"])
            if horizon == "6":
                for value in ("gain", "loss"):
                    match(
                        key + " " + value,
                        row[value],
                        decisions["added"][value + ("6" if kind == "real" else "_end")],
                    )


def verify(folder: Path) -> None:
    """Check counts only. No outcomes change any decision."""
    decisions = votes(folder)
    labels(folder, decisions)
    extension(folder, decisions)
    print(f"{folder} agrees on decisions, outcomes, link groups and repeated writing")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    verify(Path(__file__).parent / parser.parse_args().split)
