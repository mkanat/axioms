"""Read the four fixed-prefix decisions before checking the authored position."""

from __future__ import annotations

import argparse
import csv
import subprocess
import sys
from array import array
from bisect import bisect_right
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.prose.joint.run import WORK, program
from ai.training.prose.run import home

MISSING = 2**32 - 1


def numbers(path: Path) -> array[int]:
    """Read only after all decisions are on disk."""
    out = array("I")
    if sys.byteorder != "little" or out.itemsize != 4 or path.stat().st_size % 4:
        raise ValueError("Expected little-endian four-byte integers")
    with path.open("rb") as f:
        out.fromfile(f, path.stat().st_size // 4)
    return out


def author(
    row: dict[str, str], tokens: array[int], bounds: list[int], starts: array[int]
) -> int:
    """Return the authored position, with no guess after an earlier End."""
    i, j = int(row["request"]), int(row["j"])
    r = bisect_right(bounds, i) - 1
    p = i + r + 3 + j
    return tokens[p] if p < starts[r + 1] else MISSING


def answers(root: Path, split: str, work: Path) -> None:
    """Pair controls at one position per article with a later transfer."""
    data = root / "prose" / split
    tokens = numbers(data / "text")
    starts = numbers(data / "starts")
    bounds = [p - i - 2 for i, p in enumerate(starts)]
    groups: dict[tuple[str, str, str], Counter[str]] = {}
    with (work / "intervals").open(encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            x = int(row["x"])
            a, b = int(row["proposed"]), int(row["free"])
            target = author(row, tokens, bounds, starts)
            expected = target == x
            issued = target != MISSING and a == target
            free = target != MISSING and b == target
            scopes = [
                "all",
                "same_prefix" if int(row["same"]) else "changed_prefix",
                "exact" if int(row["exact"]) else "position_only",
                "known" if not int(row["unknown"]) else "unknown",
                "status_" + row["status"],
            ]
            if int(row["width"]) + 2 > 32:
                scopes.append("beyond_budget")
            for scope in scopes:
                key = scope, "all" if int(row["shifted"]) else "prior", row["window"]
                groups.setdefault(key, Counter()).update(
                    {
                        "n": 1,
                        "author_here": int(target not in {0, MISSING}),
                        "longer": int(row["later"]),
                        "confirmed": int(row["confirmed"]),
                        "same_mass": int(a == x),
                        "direct_right": int(expected),
                        "right": int(issued),
                        "gain": int(issued and not expected),
                        "loss": int(expected and not issued),
                        "free_right": int(free),
                        "gain_free": int(issued and not free),
                        "loss_free": int(free and not issued),
                    }
                )
    save_groups(work, groups)


def save_groups(work: Path, groups: dict[tuple[str, str, str], Counter[str]]) -> None:
    """Keep the same denominator for the four elections on each subset."""
    with (work / "effects").open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        fields = list(next(iter(groups.values()), {}))
        writer.writerow(["scope", "origins", "window", *fields])
        for key, value in sorted(groups.items()):
            if value["right"] + value["loss"] != value["direct_right"] + value["gain"]:
                raise ValueError((key, value))
            writer.writerow([*key, *(value[k] for k in fields)])


def process(split: str, *, pilot: bool) -> None:
    """Fix the direct unmarked prefix without consulting author positions."""
    base = home(pilot=pilot)
    work = WORK / "recur" / ("pilot" if pilot else split)
    with TemporaryDirectory(dir=work) as temp:
        raw = Path(temp) / "intervals"
        with raw.open("w", encoding="utf-8") as f:
            subprocess.run(
                [program("recur/interval"), base, split, work], stdout=f, check=True
            )
        raw.replace(work / "intervals")
    answers(base, split, work)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("Use pilot development only")
    process(args.split, pilot=args.pilot)
