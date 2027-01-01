"""Estimate sampling error conditional on the fixed texts and reader labels."""

from __future__ import annotations

from collections import defaultdict
from math import sqrt
from statistics import variance

from .prepare import HERE
from .score import judgments, read


def estimate(groups: dict[tuple[str, ...], list[int]]) -> tuple[float, float]:
    """Return mean and standard error for proportional stratum reweighting."""
    total = weighted = error = 0.0
    for key, data in groups.items():
        size = int(key[-1])
        n = len(data)
        total += size
        weighted += size * sum(data) / n
        if n < size:
            error += size * (size - n) * variance(data) / n
    return 100 * weighted / total, 100 * sqrt(error) / total


def paired(
    rows: list[dict[str, str]], source: str, grades: dict[str, str], d: int
) -> tuple[float, float, float, float]:
    """Evaluate the two decisions on each of the same displays."""
    rates: dict[tuple[str, ...], list[int]] = defaultdict(list)
    changes: dict[tuple[str, ...], list[int]] = defaultdict(list)
    for r in rows:
        if (r["sample"] == "large") != (source == "large"):
            continue
        k = tuple(r[col] for col in ("sample", "fold", "path", "population"))
        good = [
            int(c == "R" or (c == "A" and grades[r["id"]] == "P")) for c in r["path"]
        ]
        rates[k].append(good[d])
        changes[k].append(good[d] - good[max(0, d - 1)])
    return (*estimate(rates), *estimate(changes))


def main() -> None:
    """Report scores and successive paired changes with each set of votes."""
    votes = read(HERE / "votes.tsv")
    methods = {m: {r["id"]: r[m] for r in votes} for m in ("a", "b")}
    methods["resolved"] = judgments()
    rows = read(HERE / "sample.tsv")
    with (HERE / "precision.tsv").open("w", encoding="utf-8") as out:
        print(
            "source",
            "reader",
            "depth",
            "rate",
            "se",
            "delta",
            "delta_se",
            sep="\t",
            file=out,
        )
        for source in ("large", "small"):
            for reader, grades in methods.items():
                for d in range(4):
                    nums = paired(rows, source, grades, d)
                    print(
                        source,
                        reader,
                        d + 2,
                        *(f"{x:.5f}" for x in nums),
                        sep="\t",
                        file=out,
                    )


if __name__ == "__main__":
    main()
