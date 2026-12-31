"""Score the sensitivity table only after saving every counterfactual choice."""

from __future__ import annotations

import argparse
import subprocess
import tempfile
from pathlib import Path

from ai.training.prose.opening.interior.sensitivity.run import HERE, paths
from ai.training.prose.opening.run import compile_cpp

PANELS = ("all", "clear", "first_row", "later_row", "new", "new_origin")
CHOICES = {
    "edge": "edge",
    "tie": "tie",
    "tie_mass": "mass",
    "tie_reverse": "reverse",
    "equal": "equal",
}


def verify(text: str, comparison: Path) -> None:
    """Check original choices and all paired six counts against the earlier scorer."""
    lines = iter(text.splitlines())
    _, _, *names = next(lines).split()
    records: dict[str, dict[str, int]] = {}
    for line in lines:
        section, key, *items = line.split()
        if section != "offers":
            break
        records[key] = dict(zip(names, map(int, items), strict=True))
    panel = ""
    checks = 0
    for line in comparison.read_text(encoding="ascii").splitlines():
        tag, *row = line.split()
        if tag == "panel":
            panel = row[0]
            if panel in PANELS and records[panel]["n6"] != int(row[4]):
                raise ValueError((panel, "Changed opportunities"))
        if panel not in PANELS or tag not in CHOICES:
            continue
        counts = list(map(int, row))
        values = records[panel]
        if values[CHOICES[tag]] != counts[3]:
            raise ValueError((panel, tag, "Changed six-word score"))
        if tag == "tie":
            fields = ("changed6", "gains6", "losses6", "plus_page", "minus_page")
            if counts[5:10] != [values[x] for x in fields]:
                raise ValueError((panel, "Wrong paired counts"))
            checks += 1
    if checks != len(PANELS):
        raise ValueError("A comparison group is missing")


def score(split: str, comparison: Path) -> None:
    """Keep the per-opening change list local to the sensitivity study."""
    p = paths("full")
    with tempfile.TemporaryDirectory(dir=p.output) as temp:
        exe = compile_cpp(HERE / "measure.cpp", Path(temp))
        raw = subprocess.check_output(
            [exe, p.source, split, p.opening, p.earlier, p.output], text=True
        )
    verify(raw, comparison)
    print(raw, end="")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--comparison", type=Path)
    args = parser.parse_args()
    score(args.split, args.comparison or HERE.parent / f"{args.split}-report.txt")
