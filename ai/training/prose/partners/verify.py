"""Reconcile published counts without any source text or working ledgers."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

HERE = Path(__file__).parent
COUNTS = "n first n2 two n3 three n6 six full"
SOURCES = ("any", "across", "known")


def check(ok: bool, message: str) -> None:  # ruff: ignore[boolean-type-hint-positional-argument]
    """Require the published equalities even with assertion optimization."""
    if not ok:
        raise ValueError(message)


type Key = tuple[str, ...]
type Cells = dict[str, int]


def load(path: Path, keys: int) -> dict[Key, Cells]:
    """Reject duplicate rows and non-integer data outside the descriptors."""
    with path.open(encoding="ascii") as data:
        rows = csv.reader(data, delimiter="\t")
        fields = next(rows)[keys:]
        result: dict[Key, Cells] = {}
        for r in rows:
            key = tuple(r[:keys])
            check(key not in result, f"Repeated cells in {path}")
            result[key] = dict(zip(fields, map(int, r[keys:]), strict=True))
    return result


def equal(a: Cells, b: Cells, names: str) -> None:
    """Compare fully matched populations or their aggregate components."""
    for cell in names.split():
        check(a[cell] == b[cell], f"Different values of {cell}, {a[cell]} vs {b[cell]}")


def agreement(prefix: Path, main: int, suffix: str) -> None:
    """Check the partition of issued decisions and the exact common scores."""
    summaries = load(Path(f"{prefix}.agreement{suffix}.tsv"), 2)
    comparisons = load(Path(f"{prefix}.agreement-pairs{suffix}.tsv"), 3)
    for (trial, control, scope), p in comparisons.items():
        if scope == "eligible":
            a = summaries[(scope, trial)]
            b = summaries[(scope, control)]
            check(p["n"] == a["n"] == b["n"] == main, "Different eligible cut counts")
            check(p["gains"] - p["losses"] == a["first"] - b["first"], "First gains")
            check(p["up6"] - p["down6"] == a["six"] - b["six"], "Six gains")
            check(
                p["letter_up"] - p["letter_down"]
                == a["letter_hits"] - b["letter_hits"],
                "Alphabetic gains",
            )
    for key in COUNTS.split():
        amount = sum(summaries[(f"via_{stage}", "agreement")][key] for stage in SOURCES)
        check(
            amount == summaries[("changed", "agreement")][key], f"Stage total for {key}"
        )
    equal(
        summaries[("offered_new", "agreement")],
        summaries[("changed", "unseen")],
        COUNTS,
    )
    paired = comparisons[("agreement", "one", "eligible")]
    check(
        paired["changed"] == summaries[("changed", "agreement")]["n"], "Spurious change"
    )


def construction(prefix: Path) -> None:
    """Compare every fixed starting ballot and every subset of new placements."""
    scores = load(Path(f"{prefix}.rejoin.tsv"), 3)
    changes = load(Path(f"{prefix}.rejoin-pairs.tsv"), 4)
    for (arm, name, control, scope), p in changes.items():
        if scope == "active":
            continue
        a = scores[(arm, scope, name)]
        b = scores[(arm, scope, control)]
        equal(a, b, "n first n2 n3 n6")
        check(0 <= a["recovered_new"] <= min(a["new6"], a["six"]), "Unseen sixes")
        check(a["new6"] <= a["issued6"], "More new than issued sixes")
        for suffix, key in (
            ("2", "two"),
            ("3", "three"),
            ("6", "six"),
            ("_full", "full"),
        ):
            check(
                p[f"up{suffix}"] - p[f"down{suffix}"] == a[key] - b[key],
                f"Change in {key}",
            )
    agreement_scores = load(Path(f"{prefix}.agreement.tsv"), 2)
    original = load(Path(f"{prefix}.ballots.tsv"), 3)
    equal(
        scores[("agreement", "all", "original")],
        agreement_scores[("changed", "agreement")],
        COUNTS,
    )
    equal(
        scores[("agreement", "new_first", "original")],
        agreement_scores[("changed", "unseen")],
        COUNTS,
    )
    equal(
        scores[("across", "all", "original")],
        original[("1", "column", "across")],
        COUNTS,
    )


def matches(prefix: Path) -> None:
    """Check direct and indirect differences and the two patterns of abstention."""
    rows = load(Path(f"{prefix}.matched.tsv"), 4)
    coverage = load(Path(f"{prefix}.matched-coverage.tsv"), 1)
    for (draw, rule, pair, scope), values in rows.items():
        if pair != "actual-control" or scope != "all":
            continue
        key = (
            "matched"
            if rule == "agreement"
            else "new_pool"
            if rule.startswith("new_")
            else "pool"
        )
        check(values["n"] == coverage[(draw,)][key], f"Matched count for {rule}")
        if draw != "0":
            continue
        for cell in ["n", "before", "after", "gains", "losses", "up6", "down6"]:
            n = sum(
                rows[("0", rule, pair, subset)][cell]
                for subset in ("both", "actual_only", "control_only", "neither")
            )
            check(n == values[cell], f"Unmatched cases for {rule}, {cell}")
        actual = rows[("0", rule, "actual-base", "all")]
        other = rows[("0", rule, "control-base", "all")]
        equal(actual, other, "before prior6 n n6")
        check(
            actual["after"] == values["after"] and other["after"] == values["before"],
            "Different absolute counts",
        )


def run(where: Path, split: str) -> None:
    """Check the released tables without a training index or reference text."""
    prefix = where / split
    coverage = next(iter(load(Path(f"{prefix}.coverage.tsv"), 0).values()))
    issued = load(Path(f"{prefix}.issued.tsv"), 2)
    more = load(Path(f"{prefix}.agreement.tsv"), 2)
    for name, other in (("one", "one"), ("slot", "product"), ("replies", "replies")):
        equal(issued[("eligible", name)], more[("eligible", other)], COUNTS)
    for suffix in ("", ".8", ".16"):
        agreement(prefix, coverage["eligible_one"], suffix)
    construction(prefix)
    matches(prefix)
    print(
        f"Verified {split}, {coverage['requests']:,} openings in the source population"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--source", type=Path, default=HERE / "results")
    options = parser.parse_args()
    run(options.source, options.split)
