"""Check free continuations with independent exposure and stop counts."""

from __future__ import annotations

import argparse
import csv
import subprocess
from collections import Counter, defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.simple.write.prepare import GROUPS, PARTS, WORK
from ai.training.simple.write.run import HERE, label, path
from ai.training.simple.write.score import validate

HEIGHTS = (1, 6, 12, 24, 36)
VALUES = (
    "n",
    "through",
    "short_n",
    "short_exact",
    "end_on_time",
    "premature",
    "late",
    "limit",
    "pass",
    "repeat",
    "triple",
    "author_repeat",
    "author_triple",
    "words",
    "match",
    "issued6",
    "training6",
    "source6",
    "opening6",
    "new6",
    "new6_exact",
    "author6",
    "author_new6",
    *(key + str(h) for h in HEIGHTS for key in ("eligible", "matched")),
)


def record(totals: Counter[str], row: dict[str, str]) -> None:
    """Rows retain stops even when they fall before the sixth position."""
    r = {k: int(v) for k, v in row.items() if k not in {"method", "stop"}}
    count = r["words"]
    left = r["left"]
    stop = row["stop"]
    totals["n"] += 1
    for key in (
        "through",
        "words",
        "match",
        "repeat",
        "triple",
        "author_repeat",
        "author_triple",
    ):
        totals[key] += r[key]
    totals["short_n"] += left < 36
    totals["short_exact"] += left < 36 and bool(r["through"])
    totals["end_on_time"] += r["end_hit"]
    totals["premature"] += stop == "end" and count < left
    totals["late"] += left < 36 and count > left
    totals["limit"] += stop == "limit"
    totals["pass"] += stop == "pass"
    for h in HEIGHTS:
        totals[f"eligible{h}"] += left >= h
        totals[f"matched{h}"] += r["match"] >= h
    if left >= 6:
        totals["author6"] += 1
        totals["author_new6"] += not any(
            r[x] for x in ("author_training", "author_source", "author_opening")
        )
    if count >= 6:
        totals["issued6"] += 1
        for flag in ("training", "source", "opening"):
            totals[flag + "6"] += r[flag]
        fresh = not any(r[x] for x in ("training", "source", "opening"))
        totals["new6"] += fresh
        totals["new6_exact"] += fresh and bool(r["through"])


def summarize(prefix: Path) -> None:
    """Count first, then compare against the control on the same set of pages."""
    totals: defaultdict[tuple[int, str], Counter[str]] = defaultdict(Counter)
    with path(prefix, "long.tsv").open(encoding="utf-8") as stream:
        for row in csv.DictReader(stream, delimiter="\t"):
            record(totals[(int(row["cut"]), row["method"])], row)
    with path(prefix, "free-effects.tsv").open("w", encoding="utf-8", newline="") as f:
        out = csv.writer(f, delimiter="\t", lineterminator="\n")
        out.writerow(("cut", "method", *VALUES))
        for (cut, m), t in sorted(totals.items()):
            out.writerow((cut, m, *(t[k] for k in VALUES)))


def assess(prefix: Path, training: Path, questions: Path) -> None:
    """Give the exposure checker access to the references after issuing all replies."""
    validate(prefix)
    with TemporaryDirectory(dir=prefix.parent) as tmp:
        binary = Path(tmp) / "long"
        subprocess.run(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-Wall",
                "-Wextra",
                "-Werror",
                HERE / "long.cpp",
                "-o",
                binary,
            ],
            check=True,
        )
        subprocess.run([binary, prefix, training, questions], check=True)
    summarize(prefix)
    print(path(prefix, "free-effects.tsv"))


def main() -> None:
    """Assess a single cohort."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=PARTS)
    parser.add_argument("--group", choices=GROUPS, default="ordinary")
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    f = WORK / "pilot" if args.pilot else WORK
    assess(
        f / label(args.part, args.group),
        WORK / f"{args.group}.pairs",
        WORK / f"{args.part}.questions",
    )


if __name__ == "__main__":
    main()
