"""Keep the broad literal comparison and the effects of fixed positions separate."""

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


def write(base: Path, split: str) -> None:
    """Verify the exact effect of keeping the name with two independent scorers."""
    folder = here(base)
    inspect = compile_program("returns/fixed/score", base)
    full = compile_program("score", base)
    for method, basis, prior in (
        ("whole", "one", "primary"),
        ("column", "one_col", "columns"),
    ):
        stem = folder / "fixed" / f"{split}.{method}"
        reference = folder / f"{split}.{prior}"
        comparison = read([full, base, split, basis, "file", f"{stem}.replies"])
        before = read([full, base, split, basis, "file", reference])
        with (stem.parent / (stem.name + ".effects.tsv")).open(
            "w", encoding="utf-8"
        ) as f:
            subprocess.run([inspect, base, split, method, stem], stdout=f, check=True)
        with (stem.parent / (stem.name + ".effects.tsv")).open(encoding="utf-8") as f:
            effects = next(
                s for s in csv.DictReader(f, delimiter="\t") if s["group"] == "fixed"
            )
        old, new = (
            next(x for x in rows if x["group"] == "all")
            for rows in (before, comparison)
        )
        for k in ("1", "6", "_full"):
            delta = int(new["trial" + k]) - int(old["trial" + k])
            if delta != int(effects["win" + k]) - int(effects["lose" + k]):
                raise ValueError((method, k, delta, effects))
        if int(new["trial6"]) - int(new["base6"]) != int(effects["new6"]) - int(
            effects["literal6"]
        ):
            raise ValueError("Literal gains do not agree")
        output(stem.parent / (stem.name + ".broad.tsv"), comparison)
        print(
            method,
            effects["diff"],
            "changes,",
            effects["win6"],
            "six gains",
            effects["lose6"],
            "six losses",
            flush=True,
        )


def main() -> None:
    """Read the outcomes only after observing and issuing all answers."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    a = parser.parse_args()
    if a.pilot and a.split != "dev":
        parser.error("Use dev only for the pilot")
    write(home(pilot=a.pilot), a.split)


if __name__ == "__main__":
    main()
