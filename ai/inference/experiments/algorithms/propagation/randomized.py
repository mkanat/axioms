"""Hold out random questions from consistent drawings, without planting proofs.

Sample one of four templates and a permutation of distinct Entity labels for
each question. Use P comparing A with B, (P,B), or (A,B), or use (P,Q)
comparing A with B. Omit the last template for three Entities. For the
sparse balanced control use only the first and last templates. Remove repeated
comparisons including those with reversed alternatives. Draw distinct sites
on an 11 by 11 grid, or randomly permute the four sites 0, 1, 2, 3 on a line.

Require connected premises spanning all Entities, including a midpoint
alternative in mixed records and a pair subject in the balanced control.
The drawing witnesses one possible answer to the withheld comparison.
No filtering by whether a shortcut works or the answer is forced.
"""

# ruff: file-ignore[suspicious-non-cryptographic-random-usage, private-member-access]  # Seeded trials on the same exact fallback.
from __future__ import annotations

import csv
import sys
from collections import Counter
from contextlib import suppress
from itertools import permutations, starmap
from pathlib import Path
from random import Random
from time import perf_counter
from typing import TYPE_CHECKING, override

from ai.inference.experiments.algorithms import geometry
from ai.inference.experiments.algorithms.cases import Case
from ai.inference.experiments.algorithms.combinations.elimination import Elimination
from ai.inference.experiments.algorithms.combinations.runner import BUDGET_MS, run
from ai.inference.experiments.algorithms.combinations.triangle import Triangle
from ai.inference.experiments.algorithms.geometry import Hybrid
from ai.inference.experiments.algorithms.linear import Linear
from ai.inference.experiments.algorithms.propagation.integrated import Integrated
from ai.inference.experiments.algorithms.replay import by_gram

if TYPE_CHECKING:
    from ai.inference.experiments.algorithms.cases import Decision, Point, Query
    from ai.inference.experiments.algorithms.combinations.runner import Suite


def _sample(rng: Random, size: int, *, balanced: bool) -> Query:
    kind = rng.choice((0, 3)) if balanced else rng.randrange(min(size, 4))
    p, a, b, *rest = rng.sample(range(size), 4 if kind == 3 else 3)
    match kind:
        case 0:
            return p, a, b
        case 1:
            return p, a, (p, b)
        case 2:
            return p, a, (a, b)
        case _:
            return (min(p, rest[0]), max(p, rest[0])), a, b


def _connected(questions: list[Query], size: int) -> bool:
    groups: list[set[Point]] = []
    for question in questions:
        members = {i for p in question for i in ((p,) if isinstance(p, int) else p)}
        for other in groups.copy():
            if other & members:
                members.update(other)
                groups.remove(other)
        groups.append(members)
    return len(groups) == 1 and len(groups[0]) == size


def generate(
    seed: int, size: int, count: int, *, line: bool = False, balanced: bool = False
) -> Case:
    """Hold out one fresh comparison and compute a witness with integer coordinates."""
    rng = Random(seed)
    while True:
        questions: list[Query] = []
        while len(questions) <= count:
            p, a, b = _sample(rng, size, balanced=balanced)
            if (p, a, b) not in questions and (p, b, a) not in questions:
                questions.append((p, a, b))
        target = questions.pop()
        if _connected(questions, size) and any(
            isinstance(p if balanced else b, tuple) for p, _, b in questions
        ):
            break

    sites = rng.sample(range(size if line else 121), size)

    def pos(point: Point) -> tuple[int, int]:
        if isinstance(point, int):
            return 2 * (sites[point] % 11), 2 * (sites[point] // 11)
        (x, y), (u, v) = map(pos, point)
        return (x + u) // 2, (y + v) // 2

    def decide(p: Point, a: Point, b: Point) -> Decision:
        (x, y), (u, v), (w, z) = map(pos, (p, a, b))
        delta = (x - u) ** 2 + (y - v) ** 2 - (x - w) ** 2 - (y - z) ** 2
        return p, a, b, (delta > 0) - (delta < 0)

    return Case(
        list(starmap(decide, questions)), [target], [frozenset({decide(*target)[3]})]
    )


class Combined(Integrated):
    """Try elimination on a miss, within the original single-question budget."""

    @override
    def _exact(self, q: Query, deadline: float) -> frozenset[int]:
        self.fallback_calls += 1
        rows = [(geometry._row(p, x, y), v) for p, x, y, v in self._original]
        return Elimination._infer(geometry._row(*q), rows, deadline)  # pyrefly: ignore[protected-access]  # Share the original deadline.


def suites() -> dict[str, Suite]:
    """Compare Integrated to general and specialized baselines on one fresh query."""

    def mixed(case: Case) -> Integrated:
        return Integrated(case.facts, timeout_ms=BUDGET_MS)

    def benchmark(size: int, count: int, *, line: bool = False) -> Suite:
        return (
            lambda seed: generate(seed, size, count, line=line),
            {
                "Hybrid": lambda c: Hybrid(c.facts, timeout_ms=BUDGET_MS),
                "Elimination": lambda c: Elimination(c.facts, timeout_ms=BUDGET_MS),
                "Integrated": mixed,
                "Combined": lambda c: Combined(c.facts, timeout_ms=BUDGET_MS),
            },
        )

    return {
        "triple": (
            lambda seed: generate(seed, 3, 4),
            {
                "Triangle": lambda c: Triangle(c.facts, timeout_ms=BUDGET_MS),
                "Integrated": mixed,
            },
        ),
        "square": benchmark(4, 8),
        "line": benchmark(4, 8, line=True),
        "five": benchmark(5, 6),
        "sparse": (
            lambda seed: generate(seed, 16, 32, balanced=True),
            {"Linear": lambda c: Linear(c.facts), "Integrated": mixed},
        ),
    }


def _relabel(case: Case, seed: int) -> frozenset[int]:
    """Retry direct geometry with equivalent labelings, outside the timings."""
    for labels in Random(seed).sample(list(permutations(range(5))), 24):

        def rename(p: Point, ids: tuple[int, ...] = labels) -> Point:
            return (
                ids[p] if isinstance(p, int) else (rename(p[0], ids), rename(p[1], ids))
            )

        facts = [(rename(p), rename(a), rename(b), v) for p, a, b, v in case.facts]
        p, a, b = case.questions[0]
        with suppress(TimeoutError):
            return geometry.Euclidean(facts, timeout_ms=100).answer(
                rename(p), rename(a), rename(b)
            )
    raise TimeoutError("No completed independent test")


class _Probe(Integrated):
    """Stop after local inference to count fallbacks without repeating timeouts."""

    def shortcut(self, q: Query) -> frozenset[int] | None:
        self._prepare()
        return self._infer(q, perf_counter() + 1)


def replay(path: Path) -> None:
    """Check timed answers and count shortcut successes by replaying each seed.

    For connected cases on three to five Entities, test the full answer set
    independently including timeouts. For the balanced control use Linear.
    The original CSV and deadline results stay unchanged.
    """
    design = suites()
    with path.open(encoding="utf-8", newline="") as f:
        data = list(csv.DictReader(f))
    for name, (sample, _) in design.items():
        stats: Counter[str] = Counter()
        for record in data:
            if record["suite"] != name or record["order"] != "0":
                continue
            seed = int(record["seed"])
            case = sample(seed)
            (q,) = case.questions
            if name == "five":
                answer = _relabel(case, seed)
            elif name == "sparse":
                answer = Linear(case.facts).answer(*q)
            elif name == "triple":
                answer = geometry.Euclidean(case.facts).answer(*q)
            else:
                answer = by_gram(case)
            mask = str(sum(1 << (i + 1) for i in answer))
            observed = {
                row["masks"]
                for row in data
                if row["seed"] == record["seed"] and row["masks"]
            }
            if not case.reference[0] <= answer or observed - {mask}:
                raise ValueError(record, answer, observed)
            shortcut = _Probe(case.facts).shortcut(q)
            if shortcut is not None and shortcut != answer:
                raise ValueError(record, answer, shortcut)
            stats["fallback" if shortcut is None else "shortcut"] += 1
            stats["ties in facts"] += sum(v == 0 for *_, v in case.facts)
            stats[("forced", "partial", "open")[len(answer) - 1]] += 1
            if not observed:
                stats["missed by all"] += 1
        if stats:
            print(name, dict(stats), flush=True)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        replay(Path(sys.argv[1]))
    else:
        run(suites(), Path(__file__).with_suffix(".csv"), 31007)
