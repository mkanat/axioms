"""Validate randomized blocks and compare every method within each workload."""

from __future__ import annotations

import csv
import os
import sys
from collections import defaultdict
from itertools import combinations
from pathlib import Path
from statistics import median
from typing import NamedTuple

from ai.inference.experiments.algorithms.analyze import interval, sign_test
from ai.inference.experiments.algorithms.combinations.compare import holm

BLOCKS = 48
BUDGET_NS = 250_000_000
ROOT = Path(__file__).parent
# Single-question experiments involving a geometric solver have a common
# budget including setup. Costs for other workloads have no such cap.
LIMITED = {
    "feedback",
    "confirm",
    "weakbench",
    "substitution",
    "randomized",
    "collisions",
    "reroute",
    "resubstitute",
}


class Run(NamedTuple):
    """A row of the shared timing harness."""

    seed: int
    facts: int
    queries: int
    order: int
    ns: int
    masks: str

    def finished(self, *, limited: bool) -> bool:
        """Require a full, timely answer set including setup time."""
        return bool(self.masks) and (not limited or self.ns <= BUDGET_NS)

    def cost(self, *, limited: bool) -> int:
        """Charge a missed deadline its entire allowance."""
        return self.ns if self.finished(limited=limited) else BUDGET_NS


type Key = tuple[str, str, str, str]
type Record = dict[str, Run]
type Groups = dict[tuple[str, str], tuple[bool, list[Record]]]
type Plan = dict[tuple[str, str], tuple[str, ...]]


def design(path: Path = ROOT / "design.csv") -> Plan:
    """Use the fixed list of methods independently of the timing data."""
    plan: Plan = {}
    with path.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            experiment, suite = row["experiment"], row["suite"]
            methods = row["methods"].split()
            if (
                (experiment, suite) in plan
                or len(set(methods)) != len(methods)
                or len(methods) < 2
            ):
                raise ValueError((experiment, suite, methods))
            plan[(experiment, suite)] = tuple(methods)
    return plan


def validate(record: Record, methods: tuple[str, ...], *, limited: bool) -> None:
    """Reject missing comparisons, incompatible answers or bad masks."""
    if (
        set(record) != set(methods)
        or {t.order for t in record.values()} != set(range(len(methods)))
        or len({t[:3] for t in record.values()}) != 1
        or len({t.masks for t in record.values() if t.masks}) > 1
    ):
        raise ValueError("Unpaired runs or conflicting answers")
    for t in record.values():
        if t.ns <= 0 or t.facts < 0 or t.queries < 1:
            raise ValueError(t)
        if not t.masks and limited:
            continue
        # Consistent decisions cannot give only the two strict preferences.
        if len(t.masks) != t.queries or set(t.masks) - set("123467"):
            raise ValueError(t)


def read(
    folder: Path,
    plan: Plan,
    *,
    size: int = BLOCKS,
    timed: frozenset[str] = frozenset(LIMITED),
) -> Groups:
    """Validate case identity, randomization order, outcome sets and timeouts."""
    raw: dict[tuple[str, str, int], Record] = defaultdict(dict)
    for experiment in sorted({name for name, _ in plan}):
        with (folder / (experiment + ".csv")).open(encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                group = raw[(experiment, row["suite"], int(row["block"]))]
                if row["method"] in group:
                    raise ValueError(row)
                group[row["method"]] = Run(
                    int(row["seed"]),
                    int(row["facts"]),
                    int(row["queries"]),
                    int(row["order"]),
                    int(row["setup_ns"]) + int(row["query_ns"]),
                    row["masks"],
                )
    result: Groups = {}
    for (name, suite), methods in plan.items():
        blocks = [raw.pop((name, suite, i)) for i in range(size)]
        first = [block[methods[0]] for block in blocks]
        if len({r.seed for r in first}) != size or len({r.queries for r in first}) != 1:
            raise ValueError((name, suite))
        limited = name in timed and first[0].queries == 1
        for block in blocks:
            validate(block, methods, limited=limited)
        result[(name, suite)] = (limited, blocks)
    if raw:
        raise ValueError(raw.keys())
    return result


def completions(
    blocks: list[Record], a: str, b: str, *, limited: bool
) -> tuple[int, int, int]:
    """Count timely finishes by both methods and either one alone."""
    both = just_a = just_b = 0
    for r in blocks:
        x = r[a].finished(limited=limited)
        y = r[b].finished(limited=limited)
        both += x and y
        just_a += x and not y
        just_b += y and not x
    return both, just_a, just_b


def _results(
    groups: Groups, plan: Plan
) -> tuple[dict[Key, tuple[float | None, ...]], dict[tuple[Key, str], float]]:
    """Tabulate costs, simultaneous bounds and Holm-adjusted paired tests."""
    count = sum(len(ms) * (len(ms) - 1) // 2 for ms in plan.values())
    tests: dict[tuple[Key, str], float] = {}
    rows: dict[Key, tuple[float | None, ...]] = {}
    for (name, suite), methods in plan.items():
        limited, blocks = groups[(name, suite)]
        for a, b in combinations(methods, 2):
            key = (name, suite, a, b)
            first = [r[a].cost(limited=limited) for r in blocks]
            second = [r[b].cost(limited=limited) for r in blocks]
            ratios = [x / y for x, y in zip(first, second, strict=True)]
            wins = sum(x > 1 for x in ratios)
            losses = sum(x < 1 for x in ratios)
            tests[(key, "time")] = sign_test(wins, losses)
            both, just_a, just_b = completions(blocks, a, b, limited=limited)
            if limited:
                tests[(key, "finish")] = sign_test(just_a, just_b)
            rows[key] = (
                blocks[0][a].queries,
                BUDGET_NS // 1_000_000 if limited else None,
                median(first) / 1e6,
                median(second) / 1e6,
                median(ratios),
                *interval(ratios, count),
                wins,
                losses,
                BLOCKS - wins - losses,
                both,
                just_a,
                just_b,
                BLOCKS - both - just_a - just_b,
            )
    return rows, holm(tests)


def summarize(groups: Groups, plan: Plan) -> None:
    """Write every contrast to CSV in design order."""
    rows, adjusted = _results(groups, plan)
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(
        [
            "experiment",
            "suite",
            "A",
            "B",
            "queries",
            "budget_ms",
            "A_ms",
            "B_ms",
            "A_over_B",
            "low",
            "high",
            "B_wins",
            "A_wins",
            "ties",
            "both",
            "only_A",
            "only_B",
            "neither",
            "time_p_holm",
            "finish_p_holm",
        ]
    )
    for key, row in rows.items():
        values = (*row, adjusted[(key, "time")], adjusted.get((key, "finish")))
        out.writerow(
            [*key, *(f"{v:.8g}" if isinstance(v, float) else v for v in values)]
        )


def confirmation(folder: Path) -> None:
    """Test the prespecified completion endpoint on fresh cases only."""
    pair = ("Elimination", "Restart")
    _, blocks = read(folder, {("confirm", "five"): pair}, size=4 * BLOCKS)[
        ("confirm", "five")
    ]
    both, baseline, restart = completions(blocks, *pair, limited=True)
    print(
        f"Elimination {both + baseline}/{len(blocks)}, Restart {both + restart}/{len(blocks)}"
    )
    print(
        f"Both {both}, only Elimination {baseline}, only Restart {restart}, neither {len(blocks) - both - baseline - restart}"
    )
    print(f"McNemar exact two-sided p = {sign_test(baseline, restart):.8g}")


if __name__ == "__main__":
    directory = Path(os.environ.get("INFERENCE_RESULTS", ROOT))
    if "--confirm" in sys.argv:
        confirmation(directory)
    else:
        layout = design()
        summarize(read(directory, layout), layout)
