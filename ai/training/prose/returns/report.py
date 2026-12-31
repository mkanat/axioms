"""Publish winning replies before comparing them with the withheld continuation."""

from __future__ import annotations

import argparse
import csv
import io
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.prose.returns.run import BASES, RULES, here
from ai.training.prose.run import compile_program

type Record = dict[str, str]


def title(kind: str, rule: str) -> str:
    """Publish the requested shared names for both writing horizons."""
    if kind == "one":
        if rule == "all":
            return "primary"
        if rule == "all_columns":
            return "columns"
    return f"{kind}.{rule}.marked"


def emit(base: Path, split: str, kind: str) -> None:
    """Write one ledger per rule using only the training and visible positions."""
    folder = here(base)
    writer = compile_program("returns/emit", base)
    with TemporaryDirectory(dir=folder) as tmp:
        path = Path(tmp) / "proposals"
        for rule in (
            "all",
            "all_columns",
            *(r for r in RULES if r not in {"all", "all_columns"}),
        ):
            output = folder / f"{split}.{title(kind, rule)}"
            print(output, flush=True)
            subprocess.run([writer, base, split, kind, rule, path], check=True)
            path.replace(output)


def read(command: list[Path | str]) -> list[Record]:
    """Read a keyed count report."""
    out = subprocess.check_output(command, text=True)
    return list(csv.DictReader(io.StringIO(out), delimiter=" "))


def verify(groups: list[Record], summary: list[Record]) -> None:
    """Check two implementations against the same decisions."""
    pair = next(r for r in summary if r["group"] == "issued")
    for r in groups:
        if r["group"] != "issued" or r["method"] not in {"one", "chosen"}:
            continue
        if any(r[key] != pair[key] for key in ("pages", "n", "n2", "n3", "n6")):
            raise ValueError("Different opportunities")
        side = "base" if r["method"] == "one" else "trial"
        if any(
            r[label] != pair[side + suffix]
            for label, suffix in zip(
                ("first", "two", "three", "six", "full"),
                ("1", "2", "3", "6", "_full"),
                strict=True,
            )
        ):
            raise ValueError("Different exact responses")
        if side == "base" and any(
            r[key] != pair[common]
            for key, common in zip(
                ("diff6", "chosen_wins", "chosen_losses", "pages_up", "pages_down"),
                ("diff6", "win6", "lose6", "pages_up", "pages_down"),
                strict=True,
            )
        ):
            raise ValueError("Different gains or losses")


def output(path: Path, rows: list[Record]) -> None:
    """Keep counts and denominators side by side."""
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(
            file, fieldnames=list(rows[0]), delimiter="\t", lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(rows)


def measure(base: Path, split: str, kind: str) -> None:
    """Read the authors only after all ledger files exist."""
    folder = here(base)
    detail = compile_program("returns/details", base)
    common = compile_program("score", base)
    rows: list[Record] = []
    for rule in RULES:
        path = folder / f"{split}.{title(kind, rule)}"
        groups = read([detail, base, split, kind, rule, path])
        if rule in {"all", "all_columns"}:
            basis = "one" if rule == "all" else "one_col"
            summary = read([common, base, split, basis, "file", path])
            verify(groups, summary)
            output(path.with_name(path.name + ".broad.tsv"), summary)
            output(path.with_name(path.name + ".details.tsv"), groups)
        rows.extend(
            {"rule": rule, **r}
            for r in groups
            if r["group"] in {"issued", "first_page", "clear", "new"}
            and r["method"] in {"one", "literal", "late", "chosen"}
        )
    output(folder / f"{split}.{kind}.rules.tsv", rows)


def main() -> None:
    """Keep writing, scoring and the development-only inspection separate."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["emit", "measure", "inspect"])
    parser.add_argument("--split", choices=["dev", "test"], default="dev")
    parser.add_argument("--kind", choices=["one", "three"], default="one")
    parser.add_argument("--data", choices=list(BASES), default="full")
    a = parser.parse_args()
    if a.split == "test" and (a.data != "full" or a.action == "inspect"):
        parser.error("Development only")
    base = BASES[a.data]
    if a.action == "inspect":
        subprocess.run(
            [compile_program("returns/panels", base), base, a.kind], check=True
        )
    elif a.action == "emit":
        emit(base, a.split, a.kind)
    else:
        measure(base, a.split, a.kind)


if __name__ == "__main__":
    main()
