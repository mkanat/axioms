"""Check saved prose aggregates without opening inputs or predictions."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.prose.combined.checks.accounting import fields, require
from ai.training.prose.combined.checks.report import rows

if TYPE_CHECKING:
    from collections.abc import Iterator

type Row = dict[str, str]
LENGTHS = ("1", "2", "3", "6", "_full")
ELIGIBLE = ("n", "n2", "n3", "n6", "n")
COHORT = ("pages", "n", "n2", "n3", "n6")
OUTCOME_COUNTS = ("n", "n1", "n6", "n12", "n24", "n36")
EXACT = ("6", "12", "24", "36")


def records(path: Path) -> Iterator[tuple[Row, str]]:
    """Read a nonempty aggregate and retain its source line for errors."""
    line = 1
    for line, row in enumerate(rows(path), 2):
        yield row, f"{path}:{line}"
    require(line > 1, f"{path}: no data rows")


def paired(hits: tuple[int, ...], changes: tuple[int, ...], n: int, where: str) -> None:
    """Check hits, gains and losses on a shared denominator."""
    before, after = hits
    gain, loss, changed = changes
    require(
        min(gain, loss, before - loss, n - before - gain) >= 0
        and gain + loss <= changed
        and after - before == gain - loss,
        f"{where}: paired counts",
    )


def signs(counts: tuple[int, ...], changes: tuple[int, ...], where: str) -> None:
    """Bound positive and negative article counts by paired changes."""
    up, down, pages = counts
    gain, loss = changes
    require(
        0 <= up <= gain
        and 0 <= down <= loss
        and up + down <= pages
        and (up > 0 or gain <= loss)
        and (down > 0 or loss <= gain),
        f"{where}: article signs",
    )


def panels(
    path: Path, cohort: dict[str, tuple[int, ...]], *, broad: bool = False
) -> None:
    """Check combined panels and returns broad tables."""
    for row, where in records(path):
        pages, n, n2, n3, n6 = counts = fields(row, COHORT)
        require(0 <= pages <= n and 0 <= n6 <= n3 <= n2 <= n, where)
        label = row["group" if broad else "slice"]
        if label in {"all", "clear"}:
            require(counts == cohort.setdefault(label, counts), f"{where}: cohort")
        for k, denom in zip(LENGTHS, ELIGIBLE, strict=True):
            hits = fields(row, (f"base{k}", f"trial{k}"))
            eligible = int(row[denom])
            metric = f"{where}: {k}"
            require(all(0 <= hit <= eligible for hit in hits), metric)
            if k in {"2", "3"} or (broad and k == "_full"):
                continue
            diff = f"diff{k}" if broad or k == "1" else "diff"
            gain, loss, changed = fields(row, (f"win{k}", f"lose{k}", diff))
            require(0 <= changed <= (eligible if broad else n), metric)
            paired(hits, (gain, loss, changed), eligible, metric)
            if not broad or k == "6":
                sign_columns = (
                    ("pages_up", "pages_down") if broad else (f"up{k}", f"down{k}")
                )
                signs(fields(row, (*sign_columns, "pages")), (gain, loss), metric)


def writing(folder: Path, split: str, prior: str) -> None:
    """Check all-scope exactness and replay coverage by sample and writer."""
    outcomes: dict[tuple[str, str], Row] = {}
    cohorts: dict[str, tuple[int, ...]] = {}
    for row, where in records(folder / f"{split}.outcomes.tsv"):
        if row["scope"] != "all":
            continue
        key = row["sample"], row["method"]
        outcomes[key] = row
        counts = fields(row, OUTCOME_COUNTS)
        require(counts == cohorts.setdefault(key[0], counts), f"{where}: cohort")
        for k in ("1", *EXACT):
            correct, eligible = fields(row, (f"correct{k}", f"n{k}"))
            require(0 <= correct <= eligible <= counts[0], f"{where}: exact{k}")
    for row, where in records(folder / f"{split}.pairs.tsv"):
        if row["scope"] != "all":
            continue
        key = row["sample"], row["method"]
        before, after = outcomes[(key[0], row[prior])], outcomes[key]
        require(row["n"] == after["n"], where)
        for k in EXACT:
            hits = int(before[f"correct{k}"]), int(after[f"correct{k}"])
            changes = fields(
                row, (f"added_correct{k}", f"lost_correct{k}", "different")
            )
            paired(hits, changes, int(after[f"n{k}"]), f"{where}: exact{k}")
    if prior == "prior":
        checked = set()
        for row, where in records(folder / f"{split}.checked.tsv"):
            key = row["sample"], row["writer"]
            drafts, decisions, first, later = fields(
                row, ("drafts", "decisions", "first", "later")
            )
            require(key not in checked and drafts == int(outcomes[key]["n"]), where)
            require(
                0 <= first <= drafts <= decisions and 0 <= later <= decisions - drafts,
                where,
            )
            require(key[1] == "alone6" or first == drafts, f"{where}: first replay")
            checked.add(key)
        require(
            checked == {key for key in outcomes if key[1] != "author"},
            f"{folder}: replay coverage",
        )


def verify(root: Path, split: str) -> None:
    """Validate aggregate files for the selected split."""
    cohort: dict[str, tuple[int, ...]] = {}
    for ballot in ("next", "six"):
        panels(root / "combined/tables" / f"{split}.{ballot}.panels.tsv", cohort)
    for study in ("returns", "returns/fixed", "returns/support"):
        paths = sorted((root / study / "tables").glob(f"{split}.*.broad.tsv"))
        require(paths, f"{study}: no {split} broad tables")
        for path in paths:
            panels(path, cohort, broad=True)
    writing(root / "free/tables", split, "prior")
    writing(root / "free/echo/tables", split, "baseline")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    split = parser.parse_args().split
    verify(Path(__file__).resolve().parent, split)
    print(f"{split}: saved prose tables verified")
