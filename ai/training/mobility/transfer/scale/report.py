"""Audit the evidence and replay the two samples against saved judgments."""

from __future__ import annotations

from collections import Counter, defaultdict
from math import comb
from pathlib import Path
from random import Random
from statistics import median
from typing import TYPE_CHECKING

from ai.training.mobility.transfer.scale.generate import LIMITS
from ai.training.mobility.transfer.scale.review import blind, read, sample

if TYPE_CHECKING:
    from ai.training.mobility.transfer.scale.review import Edit, Series


def census(series: Series) -> None:
    """Summarize the full frame of held positions before sampling."""
    for (limit, rule), edits in sorted(series.items()):
        rows = list(edits.values())
        print(
            limit, rule, len(rows), len({e.a for e in rows}), len({e.doc for e in rows})
        )
        print("most common", Counter(e.b for e in rows).most_common(4))
        print("median forward", round(median(e.shared / e.size_a for e in rows), 4))
        high = [e for e in rows if e.high(90)]
        for name, group in [
            ("all", rows),
            ("high", high),
            ("95", [e for e in high if e.high(95)]),
        ]:
            print(
                name,
                len(group),
                Counter(e.sight for e in group),
                "10x frequency",
                sum(e.count_b >= 10 * e.count_a for e in group),
                "reverse <=10%",
                sum(e.shared * 10 <= e.size_b for e in group),
                "and",
                sum(e.b == "and" for e in group),
            )
        print(
            "shared",
            Counter(
                "under 100"
                if e.shared < 100
                else "100-999"
                if e.shared < 1000
                else "1000+"
                for e in rows
            ),
        )
        print("changed since 1M", sum(e.b != series[(1, rule)][e.key].b for e in rows))


def tail(n: int, p: float, c: int) -> float:
    """Probability of at least c failures in n independent draws."""
    return sum(comb(n, i) * p**i * (1 - p) ** (n - i) for i in range(c, n + 1))


def boot(documents: list[str], points: list[int]) -> tuple[float, float]:
    """Resample whole documents, keeping each paired change together."""
    groups: dict[str, list[int]] = defaultdict(list)
    for doc, point in zip(documents, points, strict=True):
        groups[doc].append(point)
    stats = [(sum(group), len(group)) for group in groups.values()]
    rng = Random(290143)  # ruff: ignore[suspicious-non-cryptographic-random-usage]
    results = []
    for _ in range(5000):
        selected = rng.choices(stats, k=len(stats))
        results.append(sum(x for x, _ in selected) / sum(n for _, n in selected))
    results.sort()
    return round(results[125], 4), round(results[4874], 4)


def labels() -> tuple[dict[int, str], set[int]]:
    """Check both independent reads and the disposition of every difference."""
    data: dict[int, str] = {}
    agreed = set()
    counts: Counter[tuple[str, str]] = Counter()
    for line in (
        Path(__file__)
        .with_name("judgments.tsv")
        .read_text(encoding="utf-8")
        .splitlines()
    ):
        key, first, second, final = line.split()
        if (
            int(key) in data
            or {first, second, final} - set("GFU")
            or (first == second and first != final)
        ):
            raise ValueError(line)
        counts[(first, second)] += 1
        data[int(key)] = final
        if first == second == "F":
            agreed.add(int(key))
    print("readers", counts)
    return data, agreed


def main() -> None:
    """Show denominators, individual rates, and both directions of paired change."""
    print("size", tail(96, 0.05, 10), "power", tail(96, 0.15, 10))
    series = read()
    census(series)
    sampled = sample(series)
    ids = blind(sampled)
    verdicts, agreed = labels()
    if set(ids.values()) != set(verdicts):
        raise ValueError("Missing or extra judgments")
    score = {e: verdicts[key] for e, key in ids.items()}
    groups: dict[tuple[str, int, str], list[Edit]] = defaultdict(list)
    for name, limit, e in sampled:
        groups[(name, limit, e.rule)].append(e)
    for key, rows in groups.items():
        docs = [e.doc for e in rows]
        print(
            key,
            len(set(rows)),
            len(set(docs)),
            len({e.a for e in rows}),
            Counter(score[e] for e in rows),
            boot(docs, [int(score[e] == "G") for e in rows]),
        )
        print(Counter((e.sight, score[e]) for e in rows))
        print("high", Counter(score[e] for e in rows if e.high(90)))
        print(
            "shared",
            Counter(
                (
                    "under 100"
                    if e.shared < 100
                    else "100-999"
                    if e.shared < 1000
                    else "1000+",
                    score[e],
                )
                for e in rows
            ),
        )
        if key[0] == "primary":
            print(
                "distinct failed positions",
                len({e.key for e in rows if score[e] == "F"}),
                "both readers failed",
                len({e.key for e in rows if ids[e] in agreed}),
            )
            print(
                "replacements",
                Counter(e.b for e in rows),
                "p",
                tail(len(rows), 0.05, sum(score[e] == "F" for e in rows)),
            )
            print(
                "range",
                min(e.shared for e in rows),
                max(e.shared for e in rows),
                "10x",
                sum(e.count_b >= 10 * e.count_a for e in rows),
                "weak reverse",
                sum(e.shared * 10 <= e.size_b for e in rows),
            )
    for left, right in [((k, "free"), (k, "band")) for k in LIMITS] + [
        ((1, r), (100, r)) for r in ("free", "band")
    ]:
        a = groups[("paired", *left)]
        b = groups[("paired", *right)]
        if [x.key for x in a] != [y.key for y in b]:
            raise ValueError("Unpaired evaluations")
        changes = [
            int(score[y] == "G") - int(score[x] == "G")
            for x, y in zip(a, b, strict=True)
        ]
        print(
            left,
            right,
            "changed",
            sum(x.b != y.b for x, y in zip(a, b, strict=True)),
            Counter(changes),
            boot([x.doc for x in a], changes),
        )


if __name__ == "__main__":
    main()
