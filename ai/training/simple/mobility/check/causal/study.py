"""Test every earlier pair combination and every single earlier or final page."""

from __future__ import annotations

import sqlite3
import tempfile
from collections import Counter
from contextlib import closing
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.mobility.check.causal.forward import (
    Reading,
    check_origins,
    read,
)
from ai.training.simple.mobility.check.causal.paths import (
    collect,
    reaches,
    targets,
)
from ai.training.simple.mobility.check.causal.revoke import Case, Change, remaining
from ai.training.simple.mobility.check.replay import (
    LEDGERS,
    WORK,
    report,
    run,
    teachers,
    training,
)

if TYPE_CHECKING:
    from collections.abc import Iterable
    from io import TextIOWrapper

    from ai.training.simple.mobility.check.causal.paths import (
        Exchange,
        Graph,
        Lesson,
        Placement,
    )
    from ai.training.simple.mobility.check.observe import Pair
    from ai.training.simple.mobility.check.replay import ReadRows

OUT = WORK / "causal"
type Results = dict[Change, tuple[Placement, ...]]


def pages(ids: Iterable[int]) -> str:
    """List source page ordinals once in increasing order."""
    return ",".join(map(str, sorted(set(ids)))) or "-"


def exchanges(pairs: Iterable[Exchange]) -> str:
    """List the two phrases of each teaching pair in reading order."""
    return ", ".join(x + " → " + y for x, y in sorted(set(pairs))) or "-"


def label(node: Lesson) -> tuple[str, str, str]:
    """Convert a subset of row classes to its letters."""
    return (
        *node.pair,
        "".join(c for i, c in enumerate("ABC") if node.classes & (1 << i)),
    )


def record_graph(graph: Graph, out: Path) -> None:
    """Save each set of possible teachers once, even if it has several uses."""
    with (
        (out / "lessons.tsv").open("w", encoding="utf-8") as compact,
        (out / "positions.tsv").open("w", encoding="utf-8") as long,
    ):
        print(
            "x",
            "y",
            "classes",
            "via_x",
            "via_y",
            "via_classes",
            "pages",
            sep="\t",
            file=compact,
        )
        print(
            "x",
            "y",
            "classes",
            "page",
            "p",
            "q",
            "neighbors_en",
            "neighbors_simple",
            "round",
            sep="\t",
            file=long,
        )
        for n, sites in sorted(graph.items()):
            by_origin: dict[tuple[str, str, str], list[int]] = {}
            for s in sites:
                print(*label(n), *s.place, sep="\t", file=long)
                choices = [label(t) for t in s.via] or [("-", "-", "-")]
                for key in choices:
                    by_origin.setdefault(key, []).append(s.place.page)
            for key, ids in sorted(by_origin.items()):
                print(*label(n), *key, pages(ids), sep="\t", file=compact)


def verify(graph: Graph, case: Case, text: dict[int, Pair]) -> Results:
    """Require every predicted subset of positions to recur in a fresh reading."""
    reader = Reading(text, case.sources | case.final)
    results: Results = {}
    for change in case.changes():
        expected = remaining(graph, case, change)
        actual = reader.placements(case.goal.pair, change)
        if expected != actual:
            raise ValueError(
                ("Different sites in replay", case.goal, change, expected, actual)
            )
        results[change] = actual
    return results


def describe(case: Case, results: Results) -> tuple[str | int, ...]:
    """Show each target and name all single deletions that would cost publication."""

    def decisive(pool: frozenset[Exchange]) -> str:
        return exchanges(
            t for t in pool if not reaches(results[Change(frozenset({t}))], 3)
        )

    def decisive_pages(pool: frozenset[int]) -> str:
        return pages(p for p in pool if not reaches(results[Change(page=p)], 3))

    def minima(pool: frozenset[Exchange]) -> tuple[int, int]:
        lengths = [
            (len(k.banned), kept)
            for k, kept in results.items()
            if k.banned and k.banned <= pool
        ]
        return (
            min(n for n, r in lengths if not reaches(r, 3)),
            min(n for n, r in lengths if not r),
        )

    return (
        *case.goal.pair,
        len(case.final),
        len(case.sources),
        len(case.seeds),
        len(case.intermediate),
        *minima(case.seeds),
        *minima(case.seeds | case.intermediate),
        decisive(case.seeds),
        decisive(case.intermediate),
        decisive_pages(case.sources),
        decisive_pages(case.final),
    )


def kind(case: Case, k: Change) -> str:
    """Identify the unit of intervention for each comparison."""
    if k.page is not None:
        return "source" if k.page in case.sources else "final"
    if not k.banned:
        return "baseline"
    if len(k.banned) == 1:
        return "seed" if k.banned <= case.seeds else "intermediate"
    return "several"


class Summary(NamedTuple):
    """Count both targets and interventions, which have different denominators."""

    checks: Counter[str]
    totals: Counter[tuple[str, str]]
    goals: Counter[tuple[str, str]]
    minima: Counter[tuple[str, int]]
    pairs: dict[Exchange, Counter[str]]


def measure(
    case: Case, results: Results, stats: Summary, details: TextIOWrapper
) -> None:
    """Distinguish the losses of evidence, publication and every placement."""
    if case.sources & case.final or case.seeds & case.intermediate:
        raise ValueError(("Overlapping roles need separate reporting", case.goal))
    seen: set[tuple[str, str]] = set()
    for k, r in results.items():
        role = kind(case, k)
        ok = reaches(r, 3)
        print(
            *case.goal.pair,
            role,
            exchanges(k.banned),
            k.page if k.page is not None else "-",
            len(r),
            len({s.ordinary for s in r}),
            len({s.simple for s in r}),
            int(ok),
            pages(s.page for s in r),
            sep="\t",
            file=details,
        )
        stats.checks[role] += 1
        if len(k.banned) == 1:
            pair = next(iter(k.banned))
            counts = stats.pairs.setdefault(pair, Counter())
            counts[role] += 1
            counts["sites"] += len(case.final)
            counts["lost"] += len(case.final) - len(r)
            counts["unpublished"] += int(not ok)
            counts["erased"] += int(not r)
        if role in {"baseline", "several"}:
            continue
        for outcome, holds in (
            ("tested", True),
            ("lost_sites", len(r) < len(case.final)),
            ("lost_publication", not ok),
            ("lost_by_diversity", not ok and len(r) >= 3),
            ("zero_sites", not r),
        ):
            if holds:
                stats.totals[(role, outcome)] += 1
                seen.add((role, outcome))
    stats.goals.update(seen)


def save(stats: Summary, out: Path) -> None:
    """Keep the complete distribution of the smallest successful interventions."""
    with (out / "origins.tsv").open("w", encoding="utf-8") as f:
        columns = ("seed", "intermediate", "sites", "lost", "unpublished", "erased")
        print("x", "y", *columns, sep="\t", file=f)
        for pair, counts in sorted(stats.pairs.items()):
            print(*pair, *(counts[c] for c in columns), sep="\t", file=f)
    with (out / "counts.tsv").open("w", encoding="utf-8") as f:
        print("unit", "event", "interventions", "targets", sep="\t", file=f)
        for role in ("seed", "intermediate", "source", "final"):
            for outcome in (
                "tested",
                "lost_sites",
                "lost_publication",
                "lost_by_diversity",
                "zero_sites",
            ):
                print(
                    role,
                    outcome,
                    stats.totals[(role, outcome)],
                    stats.goals[(role, outcome)],
                    sep="\t",
                    file=f,
                )
        for (name, n), count in sorted(stats.minima.items()):
            print(name, n, "-", count, sep="\t", file=f)
        for role, count in sorted(stats.checks.items()):
            print(role, "forward_checks", count, "-", sep="\t", file=f)


def analyze(db: sqlite3.Connection, out: Path, source: ReadRows = training) -> None:
    """Build a support graph and reverse every change on the source texts."""
    goals = targets(db)
    graph = collect(db, goals, source)
    record_graph(graph, out)
    text = read(source, {s.place.page for sites in graph.values() for s in sites})
    check_origins(graph, text, teachers(db, 2))
    stats = Summary(Counter(), Counter(), Counter(), Counter(), {})
    keys = (
        "seeds_to_unpublish",
        "seeds_to_erase",
        "pairs_to_unpublish",
        "pairs_to_erase",
    )
    with (
        (out / "goals.tsv").open("w", encoding="utf-8") as summary,
        (out / "runs.tsv").open("w", encoding="utf-8") as details,
    ):
        print(
            "x",
            "y",
            "placements",
            "earlier_pages",
            "seeds",
            "intermediate",
            *keys,
            "critical_seed",
            "critical_intermediate",
            "critical_source",
            "critical_final",
            sep="\t",
            file=summary,
        )
        print(
            "x",
            "y",
            "unit",
            "banned",
            "omitted",
            "retained",
            "contexts_en",
            "contexts_simple",
            "published",
            "pages",
            sep="\t",
            file=details,
        )
        for goal in goals:
            case = Case.trace(graph, goal)
            results = verify(graph, case, text)
            measure(case, results, stats, details)
            row = describe(case, results)
            print(*row, sep="\t", file=summary)
            for key, value in zip(keys, row[6:10], strict=True):
                stats.minima[(key, int(value))] += 1
    save(stats, out)
    print(
        "targets",
        len(goals),
        "source_and_final_pages",
        len(text),
        "checks",
        stats.checks.total(),
        sep="\t",
    )


def main() -> None:
    """Reconstruct the entire training database before selecting any target."""
    OUT.mkdir(parents=True, exist_ok=True)
    with (
        tempfile.TemporaryDirectory(dir=OUT) as temp,
        closing(sqlite3.connect(Path(temp) / "original.db")) as db,
    ):
        phases = run(db, training)
        report(db, phases, LEDGERS)
        analyze(db, OUT)


if __name__ == "__main__":
    main()
