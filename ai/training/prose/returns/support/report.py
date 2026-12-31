"""Check the effects of variation against a second scoring pass."""

from __future__ import annotations

import argparse
import csv
import subprocess
from typing import TYPE_CHECKING

from ai.training.prose.returns.report import output, read
from ai.training.prose.returns.run import here
from ai.training.prose.run import compile_program, home

if TYPE_CHECKING:
    from pathlib import Path


def verify(common: dict[str, str], check: dict[str, str]) -> None:
    """Verify exact author counts, paired differences and article directions."""
    for k in ("n", "pages", "n6", "win1", "lose1", "win6", "lose6", "diff6"):
        if common[k] != check[k]:
            raise ValueError((k, common, check))
    for k, v in (
        ("base6", "old6"),
        ("trial6", "new6"),
        ("pages_up", "up"),
        ("pages_down", "down"),
    ):
        if common[k] != check[v]:
            raise ValueError((k, common, check))
    if int(common["trial_full"]) - int(common["base_full"]) != int(
        check["win_full"]
    ) - int(check["lose_full"]):
        raise ValueError("Inconsistent outcomes through End")


def write(base: Path, split: str) -> None:
    """Verify two implementations using the same issued answers."""
    folder = here(base) / "support"
    inspect = compile_program("returns/support/score", base)
    full = compile_program("score", base)
    for method, basis in (
        ("whole", "one"),
        ("column", "one_col"),
    ):
        stem = folder / f"{split}.{method}"
        comparison = read([full, base, split, basis, "file", f"{stem}.replies"])
        path = folder / (stem.name + ".effects.tsv")
        with path.open("w", encoding="utf-8") as f:
            subprocess.run([inspect, base, split, method, stem], stdout=f, check=True)
        with path.open(encoding="utf-8") as f:
            effects = {r["group"]: r for r in csv.DictReader(f, delimiter="\t")}
        groups = {r["group"]: r for r in comparison}
        for key, label in (
            ("issued", "selected"),
            ("issued_clear", "clear"),
            ("issued_new", "new"),
        ):
            if key in groups or label in effects:
                verify(groups[key], effects[label])
        new = groups["all"]
        change = effects["confirmed"]
        for k in ("1", "6"):
            for prefix in ("win", "lose"):
                if new[prefix + k] != change[prefix + k]:
                    raise ValueError((method, k, prefix, new, change))
        output(folder / (stem.name + ".broad.tsv"), comparison)
        print(
            method,
            change["diff"],
            "changes,",
            change["win6"],
            "six gains",
            change["lose6"],
            "six losses",
            flush=True,
        )


def main() -> None:
    """Use a separate scoring step after writing."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    a = parser.parse_args()
    if a.pilot and a.split != "dev":
        parser.error("Use dev only for the pilot")
    write(home(pilot=a.pilot), a.split)


if __name__ == "__main__":
    main()
