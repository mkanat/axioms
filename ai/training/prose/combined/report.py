"""Count the effects of resolving competing observations after writing."""

from __future__ import annotations

import argparse
import csv
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.prose.combined.run import mode, stamp
from ai.training.prose.returns.report import output, read
from ai.training.prose.run import compile_program, home


def verify(panels: Path, common: list[dict[str, str]]) -> None:
    """Compare our counts with the common literal-vs-issued scorer."""
    with panels.open(encoding="utf-8") as f:
        mine = next(
            r
            for r in csv.DictReader(f, delimiter="\t")
            if r["trial"] == "combined"
            and r["comparison"] == "one"
            and r["slice"] == "all"
        )
    theirs = next(r for r in common if r["group"] == "all")
    for key in (
        "pages",
        "n",
        "n2",
        "n3",
        "n6",
        "diff1",
        "base1",
        "trial1",
        "win1",
        "lose1",
        "base2",
        "trial2",
        "base3",
        "trial3",
        "base6",
        "trial6",
        "win6",
        "lose6",
        "base_full",
        "trial_full",
        "pages_up",
        "pages_down",
    ):
        local = {"pages_up": "up6", "pages_down": "down6"}.get(key, key)
        if mine[local] != theirs[key]:
            raise ValueError((key, mine[local], theirs[key]))
    print(
        mine["n"],
        "openings,",
        mine["trial1"],
        "next,",
        mine["trial6"],
        "six,",
        mine["trial_full"],
        "through End or six",
        flush=True,
    )


def report(split: str, *, pilot: bool = False) -> None:
    """Write the paired results and every outcome against One on the same openings."""
    base = home(pilot=pilot)
    score = compile_program("combined/score", base)
    common = compile_program("score", base)
    folder = score.parent
    with TemporaryDirectory(dir=folder) as tmp:
        path = Path(tmp)
        stamp(
            [
                folder / f"{split}.{k}"
                for k in ("next", "six", "next.decisions", "six.decisions")
            ],
            path / "sha256",
        )
        if (path / "sha256").read_bytes() != (folder / f"{split}.sha256").read_bytes():
            raise ValueError("Unverified ledgers")
        for kind, basis in (("next", "one_col"), ("six", "one")):
            table = path / f"{split}.{kind}.panels.tsv"
            with table.open("w", encoding="utf-8") as f:
                subprocess.run(
                    [score, base, split, mode(pilot=pilot), kind], check=True, stdout=f
                )
            rows = read(
                [common, base, split, basis, "file", folder / f"{split}.{kind}"]
            )
            verify(table, rows)
            table.replace(folder / table.name)
            output(folder / f"{split}.{kind}.broad.tsv", rows)


def main() -> None:
    """Use only ledgers that have already been written."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("Use only dev for the pilot")
    report(args.split, pilot=args.pilot)


if __name__ == "__main__":
    main()
