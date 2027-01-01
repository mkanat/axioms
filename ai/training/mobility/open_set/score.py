"""Estimate candidate precision with exact finite-population lower limits."""

from __future__ import annotations

from collections import Counter, defaultdict
from functools import cache
from math import comb
from typing import NamedTuple

from .generate import HERE, WORK, gaps
from .review import table
from .sample import BANDS, LABELS, band

DIRECT = BANDS[4:]
RULES = {
    "pool": BANDS,
    "expanded": BANDS[2:],
    "inferred": BANDS[2:4],
    "few": ("few",),
    "many": ("many",),
    "direct": DIRECT,
    "two": tuple(b for b in DIRECT if b[1:] != "1"),
    "five": ("d5", "d10", "w5", "w10"),
    "ten": ("d10", "w10"),
    "window": BANDS[8:],
}


@cache
def lower(size: int, n: int, passes: int, parts: int) -> int:
    """Invert the hypergeometric upper tail with Bonferroni across strata."""
    if size == n or passes == 0:
        return passes
    lo, hi = passes - 1, size - n + passes
    total = comb(size, n)
    while hi - lo > 1:
        k = (lo + hi) // 2
        tail = sum(
            comb(k, j) * comb(size - k, n - j) for j in range(passes, min(k, n) + 1)
        )
        if tail * 20 * parts >= total:
            hi = k
        else:
            lo = k
    return hi


class Group(NamedTuple):
    """Totals for one band in a document half."""

    eligible: set[int]
    exact: set[int]
    count: int
    votes: Counter[str]


def inventory(label: str) -> dict[tuple[str, str], Group]:
    """Check every reviewed item against the complete enumeration."""
    votes = {r["id"]: r["final"] for r in table("votes.tsv")}
    draws = {
        (int(r["gap"]), r["word"]): r for r in table("draw.tsv") if r["size"] == label
    }
    seen: dict[tuple[str, str], set[int]] = defaultdict(set)
    exact: dict[tuple[str, str], set[int]] = defaultdict(set)
    counts: Counter[tuple[str, str]] = Counter()
    graded: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    for s in (WORK / (label + ".tsv")).read_text().splitlines():
        key, w, d, a, f = s.split()
        k = int(key)
        q = gaps()[k]
        h = q.half, band(int(d), int(a), int(f))
        seen[h].add(k)
        if w == q.tokens[q.i].casefold():
            exact[h].add(k)
        else:
            counts[h] += 1
            if (r := draws.pop((k, w), None)) is not None:
                if (r["half"], r["band"]) != h:
                    raise ValueError(r)
                graded[h][votes[r["id"]]] += 1
    if draws:
        raise ValueError("Unmatched draw")
    for h in counts:
        if graded[h].total() != min(60, counts[h]):
            raise ValueError(h)
    return {h: Group(seen[h], exact[h], counts[h], graded[h]) for h in seen}


def summarize(groups: list[Group]) -> list[str | int | float]:
    """Pool masses and restore simple random draws to their populations."""
    covered = {k for g in groups for k in g.eligible}
    exact = sum(len(g.exact) for g in groups)
    others = sum(g.count for g in groups)
    n = exact + others
    draws = sum(g.votes.total() for g in groups)
    parts = sum(g.count > g.votes.total() for g in groups)
    bound = sum(lower(g.count, g.votes.total(), g.votes["P"], parts) for g in groups)
    p, f, u = (
        sum(g.count * g.votes[v] / g.votes.total() for g in groups if g.count)
        for v in "PFU"
    )
    return [
        len(covered),
        len({gaps()[k].doc for k in covered}),
        n,
        exact,
        draws,
        round(p, 2),
        round(f, 2),
        round(u, 2),
        percent(p + exact, n),
        percent(bound + exact, n),
        percent(p, others),
        percent(bound, others),
    ]


def percent(x: float, n: int) -> str:
    """Keep missing rates distinct from zero."""
    return f"{100 * x / n:.3f}" if n else "-"


def main() -> None:
    """Save precision and coverage together."""
    with (HERE / "results.tsv").open("w", encoding="utf-8") as out:
        print(
            *[
                "size",
                "half",
                "rule",
                "gaps",
                "covered",
                "docs",
                "candidates",
                "exact",
                "sampled",
                "P",
                "F",
                "U",
                "rate",
                "lower",
                "alternative",
                "alt_lower",
            ],
            sep="\t",
            file=out,
        )
        for label in LABELS:
            data = inventory(label)
            for half in ("a", "b", "ab"):
                total = sum(g.half in half for g in gaps().values())
                for name, bands in RULES.items():
                    groups = [
                        g for (h, b), g in data.items() if h in half and b in bands
                    ]
                    print(
                        label, half, name, total, *summarize(groups), sep="\t", file=out
                    )


if __name__ == "__main__":
    main()
