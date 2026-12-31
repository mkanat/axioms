"""Check the two joint-placement reports against the common independent scorer."""

from __future__ import annotations

import argparse
import csv
import io
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.prose.joint.gap.run import directory
from ai.training.prose.joint.run import WORK, folder, program
from ai.training.prose.run import compile_program, home

if TYPE_CHECKING:
    from collections.abc import Sequence

type Record = dict[str, str]


def scores(base: Path, split: str, ledger: Path, *, whole: bool) -> list[Record]:
    """Count all cuts with the shared scorer on the changed replies."""
    command = compile_program("score", WORK)
    mode = "one" if whole else "one_col"
    out = subprocess.check_output(
        [command, base, split, mode, "file", ledger], text=True
    )
    return list(csv.DictReader(io.StringIO(out), delimiter=" "))


def save(table: Sequence[Record], path: Path) -> None:
    """Retain all the scoring scopes with their denominators."""
    with path.open("w", encoding="utf-8", newline="") as out:
        writer = csv.DictWriter(
            out, fieldnames=list(table[0]), delimiter="\t", lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(table)


def same(common: Record, new: Record, h: str, *, gap: bool) -> None:
    """Check absolute counts as well as paired changes from the same cuts."""
    fields = {
        "n6" if h == "6" else "n": "all_n" if gap else "n",
        "base" + h: "all_before" if gap else "before",
        "trial" + h: "all_after" if gap else "after",
        "diff" + h: "changed",
        "win" + h: "gain",
        "lose" + h: "loss",
    }
    if h == "6":
        fields.update(pages_up="up", pages_down="down")
    if any(common[k] != new[v] for k, v in fields.items()):
        raise ValueError((common, new))


def read(path: Path) -> list[Record]:
    """Read the scope and control labels."""
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def prepare(split: str, *, pilot: bool, gap: bool, strong: bool, verify: bool) -> None:
    """Save reports using only already-recorded alternatives."""
    base = home(pilot=pilot)
    work = directory(split, pilot=pilot) if gap else folder(pilot=pilot)
    with TemporaryDirectory(dir=work) as temp:
        out = Path(temp)
        first = base / "prose" / "literal" / f"{split}.strong_next"
        last = first.with_name(f"{split}.strong_six")
        if not strong:
            first = last = out / "empty"
            first.touch()
        if gap:
            with (out / "report").open("w", encoding="utf-8") as f:
                subprocess.run(
                    [
                        program("gap/report"),
                        base,
                        split,
                        work,
                        first,
                        last,
                        "firm",
                        "main",
                    ],
                    stdout=f,
                    check=True,
                )
        else:
            subprocess.run(
                [program("report"), base, split, work, "primary", first, out],
                check=True,
            )
            (out / "pages").replace(work / f"{split}.pages.tsv")
        report = read(out / "report")
        if verify:
            for h in ("1", "6") if gap else ("1",):
                if gap:
                    method = "firm" if h == "1" else "main"
                    name = "firm.column.changes" if h == "1" else "main.whole.changes"
                    row = next(
                        r
                        for r in report
                        if r["group"] == "against_one"
                        and r["method"] == method
                        and r["horizon"] == h
                    )
                else:
                    name = f"{split}.primary"
                    row = next(
                        r
                        for r in report
                        if r["group"] == "all" and r["method"] == "filed"
                    )
                check = scores(base, split, work / name, whole=h == "6")
                same(next(r for r in check if r["group"] == "all"), row, h, gap=gap)
                save(check, work / (name + ".checked.tsv"))
        label = "report" if strong else "simple"
        (out / "report").replace(work / f"{split}.{label}.tsv")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--gap", action="store_true")
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--simple", action="store_true")
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    if (args.pilot or args.simple) and args.split == "test":
        parser.error("Only use full comparisons in test")
    prepare(
        args.split,
        pilot=args.pilot,
        gap=args.gap,
        strong=not (args.pilot or args.simple),
        verify=args.verify,
    )
