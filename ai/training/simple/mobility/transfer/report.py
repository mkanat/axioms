"""Retain aggregate evidence, with a stable selection of diagnostics for each partition."""

from __future__ import annotations

import argparse
import csv
from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.mobility.transfer.run import EDITIONS, HERE, OUT, PARTS
from ai.training.simple.mobility.transfer.score import verified

if TYPE_CHECKING:
    from typing import TextIO

type Row = dict[str, str]


class Variant(NamedTuple):
    """One application of the same procedure."""

    part: str
    cohort: str
    side: str

    def folder(self) -> Path:
        """Retain separate storage for the two title conditions."""
        root = OUT if self.cohort == "same" else OUT / "different"
        return root / f"{self.part}.{self.side}"


def writing(r: Row) -> bool:
    """Keep unconditional results for every method and the selected exposure checks."""
    if r["subset"] == "all":
        return True
    if (
        r["subset"] in {"clear", "backed", "clean", "six_real", "unseen_pair"}
        and r["base"] == "literal"
    ):
        return r["method"] in {"literal", "first", "second", "third", "gap", "unpaired"}
    if r["subset"] in {"proposed", "unsupported", "proposed_new_true"}:
        return r["method"] == "any_third" and r["base"] == "literal"
    return r["method"] == "third" and r["base"] == "literal"


def placement(r: Row) -> bool:
    """Report each signed position as well as the pooled and +1 trials."""
    if r["subset"] == "all":
        return r["offset"] in {"0", "1"} or r["method"] in {
            "first",
            "second",
            "third",
            "reverse",
            "farther",
            "Y_any",
            "unpaired",
        }
    return r["offset"] == "1" and r["method"] in {"first", "third", "Y_any"}


def transition(r: Row) -> bool:
    """Preserve all paired changes for the primary signed distance."""
    return r["subset"] == "all" and r["offset"] == "1"


def both(r: Row) -> bool:
    """Keep both priority orders at +1 and primary methods for other distances."""
    if r["subset"] == "all" and r["offset"] == "1":
        return r["order"] != "X_then_Y" or r["method"] in {"third", "first"}
    if r["subset"] == "all":
        return r["order"] == "Y" or (
            r["order"] == "Y_then_X" and r["method"] in {"first", "third", "skip"}
        )
    return (
        r["offset"] == "1"
        and r["order"] == "Y_then_X"
        and r["method"] in {"first", "third", "skip", "unpaired"}
    )


def refinement(r: Row) -> bool:
    """Report all unconditional refinements and the most relevant paired controls."""
    if r["subset"] == "all":
        return r["base"] == "literal" or r["method"] in {
            "initial",
            "final",
            "r2_third",
            "order_third",
            "order_second",
            "after_Y_third",
            "shorter_third",
            "shorter_first",
        }
    if r["subset"] == "eligible_tie":
        return r["method"] == "order_third" and r["base"] == "literal"
    return (
        r["subset"] == "clear"
        and r["base"] == "literal"
        and r["method"] in {"final", "order_third", "shorter", "after_Y"}
    )


def construction(r: Row) -> bool:
    """Separate six-position reconstruction from changed answers on the first position."""
    if r["subset"] == "eligible":
        return True
    return r["method"] in {"terminal", "columns", "third"} and r["base"] == "literal"


def common_page(r: Row) -> bool:
    """Compare the same observed placements with alternatives on a different page."""
    if r["offset"] == "1" and r["subset"] == "within":
        return True
    return r["method"] in {"first", "third", "reverse", "skip", "unpaired"}


def counting(r: Row) -> bool:
    """Keep the control comparisons including the subset without End."""
    return r["subset"] == "eligible" or r["method"] == "after"


SELECT = {
    "writer": writing,
    "positions": placement,
    "transitions": transition,
    "joint": both,
    "refine": refinement,
    "construction": construction,
    "within": common_page,
    "counts": counting,
}


def consistent(table: str, r: Row) -> None:
    """Check fixed denominators and independently derived arithmetic invariants."""
    n = int(r["n"])
    if table in {"positions", "joint", "within"}:
        if n != sum(int(r[f]) for f in ("win", "tie", "loss")):
            raise ValueError("Inconsistent assignment counts")
        if table == "positions" and int(r["twice"]) != 2 * int(r["win"]) + int(
            r["tie"]
        ):
            raise ValueError("Incorrect tie credit")
        if table == "within" and (
            n != sum(int(r[f]) for f in ("y_win", "y_tie", "y_loss"))
            or int(r["tie_win"]) + int(r["tie_loss"]) > int(r["y_tie"])
        ):
            raise ValueError("Inconsistent competing assignments")
    elif table == "transitions":
        if n != sum(int(r[a + b]) for a in "ltw" for b in "ltw"):
            raise ValueError("Incomplete trial transitions")
    elif int(r["gain"]) + int(r["loss"]) > int(r["changed"]) or int(r["changed"]) > n:
        raise ValueError("Changed-answer count is impossible")


def record(table: str, case: Variant, dest: TextIO) -> None:
    """Save the declared cross-section of the available raw summaries."""
    path = case.folder() / f"{table}.tsv"
    with path.open(encoding="utf-8") as data:
        reader = csv.DictReader(data, delimiter="\t")
        if not dest.tell() and reader.fieldnames:
            print("part", "cohort", "edition", *reader.fieldnames, sep="\t", file=dest)
        for row in reader:
            consistent(table, row)
            if SELECT[table](row):
                print(*case, *row.values(), sep="\t", file=dest)


def lookup(path: Path, **filters: str) -> Row:
    """Retrieve one exact aggregate by its column names."""
    with path.open(encoding="utf-8") as f:
        cases = [
            r
            for r in csv.DictReader(f, delimiter="\t")
            if all(r[k] == v for k, v in filters.items())
        ]
    if len(cases) != 1:
        raise ValueError(f"{path} has {len(cases)} matches for {filters}")
    return cases[0]


def compare(case: Variant) -> None:
    """Test agreement between programs that share only their saved decisions."""
    root = case.folder()
    original = lookup(
        root / "writer.tsv", subset="all", method="two_after", base="literal"
    )
    narrow = lookup(
        root / "refine.tsv", subset="all", method="r2_third", base="literal"
    )
    resolved = lookup(
        root / "refine.tsv", subset="all", method="after_Y", base="literal"
    )
    natural = lookup(
        root / "counts.tsv", subset="eligible", method="after", base="literal"
    )
    constructed = lookup(
        root / "construction.tsv", subset="eligible", method="terminal", base="literal"
    )
    pair = lookup(root / "positions.tsv", subset="all", offset="1", method="Y_any")
    combined = lookup(
        root / "joint.tsv", subset="all", offset="1", order="Y", method="Y_any"
    )
    for a, b, fields in (
        (original, narrow, ("changed", "gain", "loss", "six_gain", "six_loss")),
        (resolved, constructed, ("changed", "gain", "loss")),
        (natural, constructed, ("n", "next", "changed", "gain", "loss")),
        (pair, combined, ("win", "tie", "loss")),
    ):
        if any(a[f] != b[f] for f in fields):
            raise ValueError(f"Different aggregates for {case}")


def codes(case: Variant, receipts: TextIO) -> None:
    """Keep only the names and digests of the unabridged decisions."""
    for name in (
        "issued",
        "sampled",
        "chosen",
        "refined",
        "constructed",
        "counted",
        "within/sampled",
        "within/chosen",
    ):
        for line in (
            (case.folder() / f"{name}.sha256").read_text(encoding="utf-8").splitlines()
        ):
            fingerprint, file = line.split("  ", 1)
            print(
                *case,
                Path(file).relative_to(case.folder()),
                fingerprint,
                sep="\t",
                file=receipts,
            )


def influence(case: Variant, dest: TextIO) -> None:
    """Show how often the most repeated origins or pages participate at +1."""
    if not dest.tell():
        print(
            "part\tcohort\tedition\tkind\ttop\tkeys\tuses\twin\tloss\textra",
            file=dest,
        )
    groups: dict[str, list[Row]] = {"Y": [], "page": []}
    with (case.folder() / "concentration.tsv").open(encoding="utf-8") as source:
        for r in csv.DictReader(source, delimiter="\t"):
            if r["offset"] == "1":
                groups[r["kind"]].append(r)
    filters = {"subset": "all", "offset": "1", "order": "Y_then_X"}
    path = case.folder() / "joint.tsv"
    early = lookup(path, method="first", **filters)
    later = lookup(path, method="third", **filters)
    n = int(later["n"])
    win, loss = int(later["improved"]), int(later["worse"])
    extra = win - loss - int(early["improved"]) + int(early["worse"])
    for label, rows in groups.items():
        by_count = sorted((int(r["n"]) for r in rows), reverse=True)
        for rank in (0, 1, 10):
            minimum = by_count[rank - 1] if 0 < rank <= len(rows) else 0
            kept = [r for r in rows if int(r["n"]) >= minimum]
            values = [
                sum(int(r[k]) for r in kept) for k in ("n", "win", "loss", "extra")
            ]
            if not rank and values != [2 * x for x in (n, win, loss, extra)]:
                raise ValueError("Missing or duplicated participants")
            print(*case, label, rank, len(kept), *values, sep="\t", file=dest)


def prepare(part: str, folder: Path) -> None:
    """Validate the complete partition before replacing any previous tables."""
    with ExitStack() as files:
        handles = {
            key: files.enter_context(
                (folder / f"{key}.tsv").open("w", encoding="utf-8")
            )
            for key in SELECT
        }
        receipts = files.enter_context(
            (folder / "digests.tsv").open("w", encoding="utf-8")
        )
        participants = files.enter_context(
            (folder / "influence.tsv").open("w", encoding="utf-8")
        )
        print("part\tcohort\tedition\tfile\tsha256", file=receipts)
        for cohort in ("same", "different"):
            for side in EDITIONS:
                case = Variant(part, cohort, side)
                for name in (
                    "scored",
                    "tallied",
                    "both",
                    "compared",
                    "replayed",
                    "count_summary",
                    "within/checked",
                ):
                    verified(case.folder() / f"{name}.sha256")
                compare(case)
                influence(case, participants)
                for key in SELECT:
                    record(key, case, handles[key])
                codes(case, receipts)


def output(parts: list[str]) -> None:
    """Preserve one compact audit trail per split without bundling the original texts."""
    base = HERE / "results"
    base.mkdir(exist_ok=True)
    for part in parts:
        folder = base / part
        folder.mkdir(exist_ok=True)
        with TemporaryDirectory(dir=folder) as name:
            temporary = Path(name)
            prepare(part, temporary)
            for source in sorted(temporary.iterdir()):
                source.replace(folder / source.name)


def main() -> None:
    """Reduce explicitly selected partitions to their independently checkable tables."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", nargs="+", choices=PARTS)
    args = parser.parse_args()
    output(args.part)


if __name__ == "__main__":
    main()
