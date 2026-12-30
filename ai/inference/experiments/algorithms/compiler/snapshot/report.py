"""Check complete paired trials and summarize the native reader."""

from __future__ import annotations

import csv
import sys
from itertools import combinations
from pathlib import Path
from statistics import median

from ai.inference.experiments.algorithms.analyze import interval
from ai.inference.experiments.algorithms.compiler.snapshot.measure import (
    DRAWS,
    INPUTS,
    MODES,
)

type Row = dict[str, str]


def _read(path: Path) -> list[Row]:
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def _series(rows: list[Row], name: str, mode: str, kind: str, count: int) -> list[Row]:
    selected = [
        r
        for r in rows
        if r["case"] == name and r["mode"] == mode and r.get("kind", "") == kind
    ]
    if [int(r["block"]) for r in selected] != list(range(count)):
        raise ValueError((name, mode, kind))
    return selected


def _ms(rows: list[Row], field: str) -> list[float]:
    return [int(r[field]) / 1e6 for r in rows]


def report(root: Path) -> None:
    """Each latency contrast uses the same questions in both methods."""
    builds = _read(root / "builds.csv")
    reads = _read(root / "lookups.csv")
    if len(builds) != 8 * 9 or len(reads) != DRAWS * 27:
        raise ValueError("unexpected record counts")
    print("input mode size_MB peak_MiB skipped build_ms first_ms repeat_ms batch_ms")
    for name in INPUTS:
        times: dict[tuple[str, str], list[float]] = {}
        for mode in MODES:
            b = _series(builds, name, mode, "", 8)
            if any(
                len({r[k] for r in b}) != 1 for k in ("bytes", "groups", "incomplete")
            ):
                raise ValueError("inconsistent builds")
            elapsed = [
                sum(int(v) for k, v in r.items() if k.endswith("_ns")) / 1e6 for r in b
            ]
            for kind in ("advised", "repeat", "batch"):
                q = _series(reads, name, mode, kind, DRAWS)
                if any(
                    int(r["queries"]) != (12000 if kind == "batch" else 1) for r in q
                ):
                    raise ValueError("incomplete batch")
                times[(mode, kind)] = _ms(
                    q, "query_ns" if kind == "batch" else "wall_ns"
                )
            print(
                name,
                mode,
                int(b[0]["bytes"]) / 1e6,
                max(int(r["peak_kib"]) for r in b) / 1024,
                b[0]["incomplete"],
                round(median(elapsed), 3),
                *(
                    round(median(times[(mode, k)]), 3)
                    for k in ("advised", "repeat", "batch")
                ),
            )
        for kind in ("advised", "repeat", "batch"):
            for a, b_name in combinations(MODES, 2):
                ratios = [
                    x / y
                    for x, y in zip(
                        times[(a, kind)], times[(b_name, kind)], strict=True
                    )
                ]
                print(
                    name,
                    kind,
                    a,
                    b_name,
                    *(round(x, 4) for x in (median(ratios), *interval(ratios, 27))),
                )


if __name__ == "__main__":
    report(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent)
