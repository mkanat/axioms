"""Compare the seven frozen searches on the same 17 development and 24 test lists."""

from __future__ import annotations

import csv
import statistics
from pathlib import Path

HERE = Path(__file__).parent
FILES = {
    "adaptive": ["results"],
    "algebra": ["results", "blind"],
    "cascade": ["panel", "blind"],
    "clusters": ["panel", "blind"],
    "dictionary": ["panel", "blind"],
    "regions": ["results"],
    "tree": ["results"],
}


def _cost(method: str, row: dict[str, str]) -> tuple[int, int]:
    """Apply the same packed fallback on both sides of each comparison."""
    raw = int(row["packed"])
    if method == "algebra":
        base = min(raw, int(row["bytes1"]), int(row["raw_zstd"]))
        return base, min(base, int(row["bytes2"]))
    if method == "dictionary":
        return min(raw, int(row["zstd"]), int(row["one_split"])), int(row["chosen"])
    if method == "cascade":
        return int(row["single"]), int(row["final"])
    field = {"regions": "adaptive", "tree": "chosen"}.get(method, "final")
    return min(raw, int(row["baseline"])), min(raw, int(row[field]))


def _read(method: str) -> dict[str, tuple[int, int]]:
    result = {}
    for filename in FILES[method]:
        with (HERE / method / (filename + ".csv")).open() as f:
            for row in csv.DictReader(f):
                name = next(iter(row.values()))
                a, b = _cost(method, row)
                if name in result or not 0 < b <= a <= int(row["packed"]):
                    raise ValueError((method, name, a, b))
                result[name] = (a, b)
    return result


def main() -> None:
    """Regenerate the common comparison and summarize paired outcomes."""
    with (HERE / "key.csv").open() as f:
        key = {row["file"]: row["case"] for row in csv.DictReader(f)}
    methods = {m: _read(m) for m in FILES}
    inputs = sorted(methods["regions"])
    if len(inputs) != 41 or any(sorted(v) != inputs for v in methods.values()):
        raise ValueError("Inputs differ")
    rows = []
    for path in inputs:
        case = key.get(Path(path).name, "panel")
        base = {m: r[path][0] for m, r in methods.items()}
        final = {m: r[path][1] for m, r in methods.items()}
        rows.append(
            [
                path,
                case,
                min(base.values()),
                min(final.values()),
                min(final, key=final.__getitem__),
                *final.values(),
            ]
        )
    with (HERE / "comparison.csv").open("w", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(
            ["file", "case", "best_baseline", "best_final", "first_best", *methods]
        )
        writer.writerows(rows)
    for panel in (True, False):
        paths = [p for p in inputs if (Path(p).name not in key) == panel]
        if len(paths) != (17 if panel else 24):
            raise ValueError("Missing inputs")
        print("development" if panel else "held out")
        for m, v in [
            *methods.items(),
            (
                "best",
                {
                    p: (
                        min(t[p][0] for t in methods.values()),
                        min(t[p][1] for t in methods.values()),
                    )
                    for p in inputs
                },
            ),
        ]:
            pairs = [v[p] for p in paths]
            a = sum(a for a, _ in pairs)
            b = sum(b for _, b in pairs)
            savings = [100 * (x - y) / x for x, y in pairs]
            print(
                m,
                sum(x > y for x, y in pairs),
                a,
                b,
                round(100 * (a - b) / a, 2),
                round(statistics.median(savings), 2),
            )


if __name__ == "__main__":
    main()
