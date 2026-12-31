"""Let a judgment about one exchange change only that recipient."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.bridges.compare import Experiment, credit, edge, partner, transfers
from ai.training.bridges.meaning import collect, level
from ai.training.bridges.readings import displays, read_grades
from ai.training.bridges.rewrite import readings, sample
from ai.training.bridges.sets import read
from ai.training.bridges.skeptical import select

if TYPE_CHECKING:
    from collections.abc import Sequence
    from fractions import Fraction

    from ai.training.bridges.compare import Methods, Test, Winners
    from ai.training.bridges.meaning import Decisions, Grade
    from ai.training.bridges.sets import Link


def pick(items: Sequence[int | Fraction]) -> Winners:
    """Return every maximizing index."""
    return tuple(i for i, x in enumerate(items) if x == max(items))


def decisions(
    t: Test, i: int, pairs: Methods, grades: dict[Link, Grade]
) -> dict[str, Winners]:
    """Compare all choices for the same donor without the second pair constraint."""
    edges = [edge(i, partner(k, i)) for k in range(3)]
    marks = [level(grades[e]) for e in edges]
    result = {
        "original": (t.group.winner,),
        "other": t.predictions["crossed"],
        "given": pick(marks),
    }
    for mode in ("narrow", "neighbors_a", "neighbors_b"):
        result[mode] = pick([pairs[mode][e] for e in edges])
    result["given_then_original"] = (
        (t.group.winner,) if t.group.winner in result["given"] else result["given"]
    )
    result["keep_same"] = result["given"] if max(marks) == 3 else result["original"]
    return result


def summarize(
    tests: list[Test], uses: Decisions, books: Decisions, strict: Decisions
) -> None:
    """Compare the same actual opportunities at both positions."""
    info = transfers("main")
    sums: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    for t in tests:
        for i in range(4):
            result = decisions(t, i, info[t.number], uses[t.number])
            unique = result["given"]
            own = [q for q in t.later if q.case.donor == i]
            counts = [sum(q.seen[j].books >= 2 for q in own) for j in range(3)]
            edges = [(i, partner(k, i)) for k in range(3)]
            has = edges[0] in books.get(t.number, {})
            broad = [int(has and level(books[t.number][e]) == 3) for e in edges]
            exact = [
                int(ok and strict[t.number][e] == ("S", "S"))
                for ok, e in zip(broad, edges, strict=True)
            ]
            flag = any(uses[t.number][edge(*e)] == ("S", "S") for e in edges)
            for part, take in (
                ("all", True),
                ("strict_available", flag),
                ("unique", len(unique) == 1),
            ):
                if not take:
                    continue
                for method, winners in result.items():
                    bucket = sums[(part, method)]
                    bucket["donors"] += 1
                    bucket["proposals"] += len(own)
                    bucket["reading"] += has
                    for name, votes in (
                        ("positions", counts),
                        ("same", broad),
                        ("strict", exact),
                    ):
                        bucket[name + "6"] += int(6 * credit(winners, votes))
    for (part, m), bucket in sums.items():
        print(
            part,
            m,
            bucket["donors"],
            bucket["proposals"],
            bucket["reading"],
            *(
                round(bucket[name + "6"] / 6, 2)
                for name in ("positions", "same", "strict")
            ),
        )


def review() -> Decisions:
    """Read the second decision on each exchange chosen for skeptical review."""
    selected = select(readings(sample()))
    grades = read_grades(selected, "strict")
    result: Decisions = defaultdict(dict)
    for item in selected:
        result[item.group][item.edge] = grades[item.label()]
    return dict(result)


def retention(uses: Decisions, books: Decisions, strict: Decisions) -> None:
    """Ask whether the same chosen pair preserved the original use and the new use."""
    tally: Counter[tuple[int, bool, bool]] = Counter()
    for i, g in enumerate(read()):
        for (x, y), votes in books.get(i, {}).items():
            if partner(g.winner, x) == y:
                ok = level(votes) == 3
                agreed = ok and level(strict[i][(x, y)]) == 3
                tally[(level(uses[i][edge(x, y)]), ok, agreed)] += 1
    print("same pair", dict(sorted(tally.items())))


if __name__ == "__main__":
    evidence = Experiment.open()
    uses = collect(list(displays()), "uses")
    books = collect(readings(sample()), "books")
    fresh = review()
    retention(uses, books, fresh)
    summarize(evidence.trials("main", 1), uses, books, fresh)
