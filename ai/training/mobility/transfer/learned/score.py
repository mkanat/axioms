"""Report census denominators, two-way success, and paired changes with scale."""

from __future__ import annotations

import sys
from collections import Counter
from itertools import combinations
from typing import TYPE_CHECKING

from ai.training.mobility.transfer.single.common import table
from ai.training.mobility.transfer.single.encode import HERE as SINGLE
from ai.training.mobility.transfer.single.outcomes import numbers, paired
from ai.training.mobility.transfer.single.review import collect

from .place import HERE, LIMITS

if TYPE_CHECKING:
    from ai.training.mobility.transfer.single.outcomes import Row


def export(filename: str, names: str, rows: list[list[str | int | float]]) -> None:
    """Write width-checked counts without rounding a decision."""
    header = names.split()
    with (HERE / f"{filename}.tsv").open("w", encoding="utf-8") as out:
        print(*header, sep="\t", file=out)
        for r in rows:
            if len(r) != len(header):
                raise ValueError(r)
            print(*r, sep="\t", file=out)


def voted(stage: str = "learned") -> list[Row]:
    """Attach only blind judgments, reusing them across populations."""
    data = table(HERE / f"{stage}-votes.tsv")
    votes = {r["id"]: r for r in data}
    questions = table(
        HERE / ("questions.tsv" if stage == "learned" else f"{stage}.tsv")
    )
    controls = (
        (HERE / ("controls.txt" if stage == "learned" else f"{stage}-controls.txt"))
        .read_text()
        .split()
    )
    if len(votes) != len(data) or set(votes) != {r["id"] for r in questions} | set(
        controls
    ):
        raise ValueError("Ballot mismatch")
    print("Disagreements", sum(r["a"] != r["b"] for r in data), len(data))
    print("Controls", Counter(votes[k]["final"] for k in controls))
    return [
        q
        | {
            "final": votes[q["id"]]["final"],
            "agreed": votes[q["id"]]["a"] + votes[q["id"]]["b"],
        }
        for q in questions
    ]


def rates(rows: list[Row]) -> list[int | float | str]:
    """Include unanimous passes and document sensitivity with the counts."""
    docs = Counter(r["doc"] for r in rows)
    ok = Counter(r["doc"] for r in rows if r["final"] == "P")
    n, p, *_ = numbers(rows)
    omit = [round(100 * (p - ok[k]) / (n - v), 3) for k, v in docs.items() if n > v]
    return [
        *numbers(rows),
        sum(r["agreed"] == "PP" for r in rows),
        len(docs),
        len({r["a"] for r in rows}),
        min(omit, default="-"),
        max(omit, default="-"),
    ]


def both(rows: list[Row]) -> list[int]:
    """Test paired transfers on distinct designated uses in each direction."""
    sources = {r["a"]: r for r in rows}
    if len(sources) != len(rows):
        raise ValueError("Duplicate source")
    counts = Counter()
    for a, r in sources.items():
        b = r["b"]
        if b not in sources:
            counts["single"] += 1
        elif a < b:
            if sources[b]["b"] != a:
                raise ValueError("Missing reciprocal")
            count = int(r["final"] == "P") + int(sources[b]["final"] == "P")
            counts[str(count)] += 1
    return [
        sum(counts[str(k)] for k in range(3)),
        counts["2"],
        counts["1"],
        counts["0"],
        counts["single"],
    ]


def same(x: Row, y: Row) -> bool:
    """Check the complete original site, with book-local row and token index."""
    return all(x[k] == y[k] for k in ("doc", "row", "index"))


def main() -> None:
    """Report the designated censuses and their intersections."""
    data = voted()
    earlier = {tuple(sorted([r["a"], r["b"]])) for r in table(SINGLE / "book-maps.tsv")}
    result = []
    pairs: list[list[int | float | str]] = []
    full = {}
    for n in LIMITS:
        for label in ["source", "both", "book"] if n == 100 else ["source"]:
            universe = [
                q for q in data if q["millions"] == str(n) and q["group"] == label
            ]
            if label == "source":
                full[n] = {r["a"]: r for r in universe}
            for group in ("all", "other"):
                rows = [
                    q
                    for q in universe
                    if group == "all" or tuple(sorted([q["a"], q["b"]])) not in earlier
                ]
                if not rows:
                    continue
                result.append([n, label, group, *rates(rows)])
                if label != "book":
                    pairs.append([n, label, group, *both(rows)])
    changes = []
    for n, m in combinations(LIMITS, 2):
        x, y = full[n], full[m]
        common = sorted(x.keys() & y.keys())
        same_pair = [a for a in common if x[a]["b"] == y[a]["b"]]
        added = [r for a, r in y.items() if a not in x]
        lost = [r for a, r in x.items() if a not in y]
        slots = [a for a in common if same(x[a], y[a])]
        changes.append(
            [
                n,
                m,
                len(x),
                len(y),
                len(common),
                len(same_pair),
                *numbers(added)[:4],
                *numbers(lost)[:4],
                *paired([x[a] for a in slots], [y[a] for a in slots]),
                sum(x[a]["id"] != y[a]["id"] for a in slots),
            ]
        )
    export(
        "results",
        "millions group sample n pass fail unsure both_fail rate both_pass docs words omit_low omit_high",
        result,
    )
    export(
        "pairs",
        "millions group sample pairs pass_both pass_one pass_neither unpaired",
        pairs,
    )
    export(
        "changes",
        "earlier later a b common same_pair extra plus_p plus_f plus_u lost lost_p lost_f lost_u same_site both_pass loss gain neither net_pp distinct",
        changes,
    )


if __name__ == "__main__":
    if "collect" in sys.argv:
        collect("learned", HERE)
    main()
