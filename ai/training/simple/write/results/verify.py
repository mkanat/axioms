"""Check arithmetic across the compact reports, without opening any source paragraphs."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

from ai.training.simple.write.prepare import SPLITS
from ai.training.simple.write.run import digest

type Row = dict[str, str]
type Table = dict[tuple[str, ...], Row]
ROOT = Path(__file__).parent


def equal(observed: int, expected: int, key: str) -> None:
    """Identify the row on any failed identity."""
    if observed != expected:
        raise ValueError(f"{key} reports {observed}, expected {expected}")


def rows(folder: Path, name: str) -> list[Row]:
    """Use only the explicitly named released compact table."""
    with (folder / f"{name}.tsv").open(encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))


def table(data: list[Row], cohort: str, *keys: str) -> Table:
    """Reject duplicate measurements within a cohort."""
    result: Table = {}
    for row in data:
        if row["cohort"] != cohort:
            continue
        k = tuple(row[field] for field in keys)
        if k in result:
            raise ValueError(f"Duplicate {cohort} row {k}")
        result[k] = row
    return result


def difference(r: Row, reference: str, label: str) -> None:
    """Require a possible cross table of successes for the two methods."""
    n = int(r["n"])
    first = int(r["hits"])
    second = int(r[reference])
    gained, lost = int(r["gain"]), int(r["loss"])
    changed = int(r.get("changes", r.get("change", str(gained + lost))))
    equal(first, second + gained - lost, label)
    if not (
        0 <= gained <= first <= n
        and 0 <= lost <= second <= n
        and first + lost <= n
        and gained + lost <= changed <= n
        and changed <= n - (first - gained)
    ):
        raise ValueError(f"Impossible matched counts in {label}")


def exposures(row: Row, effect: Row) -> None:
    """Reconstruct source overuse, missed uses and unseen denominators."""
    label = " ".join(row[k] for k in ("group", "method"))
    n, correct = int(effect["n"]), int(effect["hits"])
    equal(int(row["real_six"]), n, label)
    equal(int(row["exact"]), correct, label)
    for key, total in (
        ("author", n),
        ("issued", int(row["six_written"])),
        ("correct", correct),
        ("recovered", correct),
    ):
        equal(sum(int(row[f"{key}_{j}"]) for j in range(8)), total, key)
    for j in range(8):
        equal(int(row[f"correct_{j}"]), int(row[f"recovered_{j}"]), label)
    equal(
        sum(int(row[k]) for k in ("overcopy", "undercopy", "both", "neither")),
        n,
        label,
    )
    for family, key in (
        ("author", "undercopy"),
        ("issued", "overcopy"),
        ("correct", "copy_exact"),
    ):
        supplied = sum(int(row[f"{family}_{j}"]) for j in (2, 3, 6, 7))
        equal(
            supplied,
            int(row[key]) + (int(row["both"]) if family != "correct" else 0),
            key,
        )


def long_replies(row: Row, repeat: Table) -> None:
    """Compare two independent counts of free completions after zero, four and eight."""
    cut, method = row["cut"], row["method"]
    equal(int(row["n"]), int(row["short_n"]) + int(row["eligible36"]), "length")
    equal(int(row["through"]), int(row["short_exact"]) + int(row["matched36"]), "End")
    equal(int(row["eligible6"]), int(row["author6"]), "available six")
    if method not in {"paired", "copy"}:
        return
    other = repeat[(cut, method)]
    for key in (
        "n",
        "words",
        "match",
        "pass",
        "limit",
        "premature",
        "late",
        "issued6",
        "eligible6",
        "through",
        "repeat",
        "author_repeat",
    ):
        equal(int(row[key]), int(other[key]), f"{cut} {method} {key}")
    equal(int(row["matched6"]), int(other["six"]), f"{cut} {method} six")


def compare(folder: Path, cohort: str) -> None:
    """Verify agreement across different scorers and independent issue jobs."""
    main = table(
        rows(folder, "effects"), cohort, "group", "method", "comparison", "question"
    )
    six = main[("all", "paired", "base", "six")]
    for (g, m), counts in table(
        rows(folder, "exposure"), cohort, "group", "method"
    ).items():
        exposures(counts, main[(g, m, "base", "six")])
        equal(int(counts["cuts"]), int(main[(g, m, "base", "next")]["n"]), "cuts")
    repeated = table(rows(folder, "recurrence-long"), cohort, "group", "method")
    for reply in table(rows(folder, "free-effects"), cohort, "cut", "method").values():
        long_replies(reply, repeated)
    for row in rows(folder, "recurrence-point"):
        if row["cohort"] == cohort and row["group"] in {"all", "start"}:
            orig = main[(row["group"], "paired", "base", "next")]
            equal(int(row["other"]), int(orig["hits"]), "paired recurrence")
            equal(int(row["n"]), int(orig["n"]), "paired questions")
    for row in rows(folder, "direction"):
        if (
            row["cohort"] == cohort
            and row["group"] in {"all", "start"}
            and row["comparison"] == "ordinary"
        ):
            orig = main[(row["group"], "paired", "base", row["question"])]
            equal(int(row["base"]), int(orig["hits"]), "signed alignment")
            equal(int(row["n"]), int(orig["n"]), "signed questions")
    turns = {
        key: int(r["paired"])
        for (key,), r in table(rows(folder, "turns"), cohort, "group").items()
    }
    equal(turns["all"], int(six["hits"]), "six by successive positions")
    equal(turns.get("gain", 0), int(six["gain"]), "gains by position")
    for group in ("gain", "new_gain"):
        for field in ("count", "first", "last"):
            total = sum(turns.get(f"{group}_{field}_{j}", 0) for j in range(1, 7))
            equal(total, turns.get(group, 0), f"{group} {field}")


def verify(folder: Path) -> None:
    """Compare checksums, exact denominators, gains, losses and overlapping records."""
    for line in (folder / "results.sha256").read_text(encoding="utf-8").splitlines():
        expected, file = line.split("  ", 1)
        if digest(folder / file) != expected:
            raise ValueError(f"Changed report file {file}")
    for name, ref in (
        ("effects", "base"),
        ("training", "base"),
        ("direction", "base"),
        ("rivals", "other"),
        ("pairings", "other"),
        ("exchange", "control"),
        ("local", "control"),
        ("recurrence-point", "other"),
    ):
        for i, row in enumerate(rows(folder, name), 2):
            difference(row, ref, f"{name} line {i}")
    for cohort in ("same", "different"):
        compare(folder, cohort)
    print(folder, "compact tables agree")


def main() -> None:
    """Read only the requested partitions."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parts", nargs="+", choices=SPLITS)
    for part in parser.parse_args().parts:
        verify(ROOT / part)


if __name__ == "__main__":
    main()
