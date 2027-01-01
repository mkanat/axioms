"""Repeat estimates after removing the ten largest candidate sets per rule."""

from __future__ import annotations

from collections import Counter, defaultdict

from .generate import HERE, WORK, gaps
from .review import table
from .sample import LABELS, band
from .score import RULES, percent


def assess(
    label: str,
    rule: str,
    rows: list[tuple[int, str, str]],
    votes: dict[tuple[int, str], str],
) -> list[str | int]:
    """Drop by set size only. Do not impute any wholly unreviewed band."""
    selected = [r for r in rows if r[2] in RULES[rule]]
    counts = Counter(k for k, _, _ in selected)
    omit = set(sorted(counts, key=lambda k: (-counts[k], k))[:10])
    n = exact = 0
    total: Counter[tuple[str, str]] = Counter()
    graded: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    for k, w, b in selected:
        if k in omit:
            continue
        n += 1
        q = gaps()[k]
        if w == q.tokens[q.i].casefold():
            exact += 1
            continue
        total[(q.half, b)] += 1
        if (k, w) in votes:
            graded[(q.half, b)][votes[(k, w)]] += 1
    p = sum(
        m * graded[h]["P"] / graded[h].total() for h, m in total.items() if graded[h]
    )
    ungraded = sum(m for h, m in total.items() if not graded[h])
    return [
        label,
        rule,
        len(selected),
        len(selected) - n,
        n,
        exact,
        ungraded,
        percent(p + exact, n),
        percent(p + exact + ungraded, n),
    ]


def main() -> None:
    """Read the same sample with no additional label selection."""
    decisions = {r["id"]: r["final"] for r in table("votes.tsv")}
    with (HERE / "sensitivity.tsv").open("w", encoding="utf-8") as f:
        print(
            *[
                "size",
                "rule",
                "total",
                "removed",
                "kept",
                "exact",
                "ungraded",
                "low",
                "high",
            ],
            sep="\t",
            file=f,
        )
        for label in LABELS:
            votes = {
                (int(r["gap"]), r["word"]): decisions[r["id"]]
                for r in table("draw.tsv")
                if r["size"] == label
            }
            rows = [
                (int(k), w, band(int(d), int(a), int(z)))
                for k, w, d, a, z in (
                    s.split()
                    for s in (WORK / (label + ".tsv")).read_text().splitlines()
                )
            ]
            for rule in RULES:
                print(*assess(label, rule, rows, votes), sep="\t", file=f)


if __name__ == "__main__":
    main()
