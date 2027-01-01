"""Grade already scored alternatives, keeping ties, paired changes and coverage."""

from __future__ import annotations

from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field
from functools import cache
from itertools import product
from multiprocessing import get_context
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.voynich.construct.conditional import corpus
from ai.training.voynich.construct.conditional.corpus import keys
from ai.training.voynich.construct.score import save
from ai.training.voynich.construct.similarity import dictionary

from .positions import METHODS, comparisons, learn, levels, order

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.voynich.construct.score import Values

    from .positions import Positions, Scores

OUT = Path(__file__).parent
HEADER = "sample panel test subset vocabulary method targets n credit_sum right ties gained lost broke_right broke_wrong tied_wrong tied_right"
SUBSETS = ("all", "exact", "agree", "disjoint")
type Decisions = tuple[int, ...]
type Labels = dict[str, set[str]]


@dataclass
class Exam:
    """Check intersections, optionally matching counts in the held documents."""

    labels: Labels
    held: Counter[str] | None = None
    used: set[str] = field(default_factory=set)


@cache
def nouns() -> dict[str, Labels]:
    """Read both independent noun checks once per worker."""
    lex = dictionary()
    return {k: lex[k] for k in ("close", "first")}


def exams(
    docs: corpus.Docs, model: dict[str, Positions], *, english: bool
) -> dict[str, Exam]:
    """Derive fresh contacts separately per word before testing for common ones."""
    counts: Counter[str] = Counter()
    pages: Labels = defaultdict(set)
    fresh: Labels = defaultdict(set)
    for name, doc in docs.items():
        for row in doc:
            for i, w in enumerate(row):
                if w not in model:
                    continue
                counts[w] += 1
                pages[w].add(name)
                for d in (-1, 1):
                    if (
                        0 <= i + d < len(row)
                        and (d, row[i + d]) not in model[w].immediate
                    ):
                        fresh[w].add(f"{d}/{row[i + d]}")
    return {
        **({k: Exam(v) for k, v in nouns().items()} if english else {}),
        "pages": Exam(pages, counts),
        "novel": Exam(fresh, counts),
    }


def ranks(scores: dict[str, Scores]) -> dict[str, Decisions]:
    """Replace exact scores with their order for fast, tie-preserving comparisons."""
    columns = [
        {s: i for i, s in enumerate(sorted(set(col)))}
        for col in zip(*scores.values(), strict=True)
    ]
    return {
        w: tuple(c[s] for c, s in zip(columns, row, strict=True))
        for w, row in scores.items()
    }


def choices(
    x: str, groups: dict[str, tuple[int, int, int]], exam: Exam
) -> Iterator[tuple[str, str]]:
    """Pair every related Y with every unrelated Z in the same matched group."""
    eligible = exam.held if exam.held is not None else exam.labels
    if x not in eligible:
        return
    related = exam.labels.get(x, set())
    buckets: dict[tuple[int, ...], tuple[list[str], list[str]]] = defaultdict(
        lambda: ([], [])
    )
    for w, key in groups.items():
        if w in eligible:
            matched = (
                (*key, exam.held[w].bit_length()) if exam.held is not None else key
            )
            buckets[matched][
                int(not related.isdisjoint(exam.labels.get(w, set())))
            ].append(w)
    for no, yes in buckets.values():
        yield from product(yes, no)


def decide(a: Decisions, b: Decisions) -> tuple[Decisions, bool]:
    """Test strict agreement of the joint choice and the two half choices."""
    row = tuple((v > u) - (v < u) for v, u in zip(a, b, strict=True))
    return row[:-2], row[-1] != 0 and row[-1] == row[-2] == row[-3]


def evaluate(
    x: str,
    model: dict[str, Positions],
    groups: dict[str, tuple[int, int, int]],
    scores: dict[str, Decisions],
    exam: Exam,
) -> tuple[dict[str, Counter[Decisions]], Values]:
    """Choose disjoint triples greedily in fold, target and unordered pair hash order."""
    counts: dict[str, Counter[Decisions]] = {k: Counter() for k in SUBSETS}
    best = None
    selected: Values = ()
    for y, z in choices(x, groups, exam):
        outcome, agrees = decide(scores[y], scores[z])
        counts["all"][outcome] += 1
        if model[y].count == model[z].count and (
            exam.held is None or exam.held[y] == exam.held[z]
        ):
            counts["exact"][outcome] += 1
        if agrees:
            counts["agree"][outcome] += 1
            if x not in exam.used and y not in exam.used and z not in exam.used:
                key = order(f"{x}/{min(y, z)}/{max(y, z)}")
                if best is None or key < best:
                    best = key
                    selected = (x, y, z, *outcome)
                    counts["disjoint"] = Counter({outcome: 1})
    if selected:
        exam.used.update(map(str, selected[:3]))
    return counts, selected


@dataclass
class Totals:
    """Accumulate individual decisions and the sum of within-target means."""

    decisions: Counter[Decisions] = field(default_factory=Counter)
    targets: int = 0
    credits: list[float] = field(default_factory=lambda: [0.0] * len(METHODS))

    def add(self, results: Counter[Decisions]) -> None:
        """Give each target equal weight across its matched alternatives."""
        n = results.total()
        if n:
            self.targets += 1
            self.decisions.update(results)
            for i in range(len(METHODS)):
                self.credits[i] += sum((1 + r[i]) * k for r, k in results.items()) / (
                    2 * n
                )

    def report(self) -> Iterator[Values]:
        """Count gains, losses and tie transitions relative to each control."""
        for i, method in enumerate(METHODS):
            n = self.decisions.total()
            pairs = Counter[tuple[int, int]]()
            for row, k in self.decisions.items():
                pairs[(row[i], row[-1])] += k
            yield (
                method,
                self.targets,
                n,
                f"{self.credits[i]:.9f}",
                sum(pairs[(1, j)] for j in (-1, 0, 1)),
                sum(pairs[(0, j)] for j in (-1, 0, 1)),
                pairs[(-1, 1)],
                pairs[(1, -1)],
                pairs[(0, 1)],
                pairs[(0, -1)],
                pairs[(-1, 0)],
                pairs[(1, 0)],
            )


def run(sample: str, large_panel: str = "s0") -> tuple[list[Values], list[Values]]:
    """Keep a word out of further disjoint examples across the sample's folds."""
    large = sample == "large"
    used: dict[str, set[str]] = defaultdict(set)
    rows: list[Values] = []
    examples: list[Values] = []
    for name, panel in keys():
        if sample != name or (large and panel != large_panel):
            continue
        train, held = corpus.load(name, panel)
        model = learn(train, 32 if large else 3)
        tests = (
            {k: Exam(v) for k, v in nouns().items()}
            if large_panel != "s0"
            else exams(held, model, english=large or name.isdigit())
        )
        for test, exam in tests.items():
            exam.used = used[test]
        totals = {(test, subset): Totals() for test in tests for subset in SUBSETS}
        for x, raw in comparisons(model, 256 if large else None):
            groups = {w: levels(x, w, r[0], model[w].count) for w, r in raw.items()}
            scores = ranks(raw)
            for test, exam in tests.items():
                results, example = evaluate(x, model, groups, scores, exam)
                if example:
                    examples.append((name, panel, test, *example))
                for subset, counts in results.items():
                    totals[(test, subset)].add(counts)
        for (test, subset), total in totals.items():
            rows.extend(
                (name, panel, test, subset, len(model), *r) for r in total.report()
            )
        print(name, panel, flush=True)
    return rows, examples


def main() -> None:
    """Save aggregate decisions and all word-disjoint high confidence examples."""
    scores = []
    examples = []
    with ProcessPoolExecutor(max_workers=4, mp_context=get_context("spawn")) as pool:
        for rows, selected in pool.map(run, ("large", *corpus.SMALL, "eva", "joined")):
            scores.extend(rows)
            examples.extend(selected)
    save(
        OUT / "choices.tsv",
        HEADER,
        scores,
    )
    save(
        OUT / "disjoint.tsv",
        "sample panel test x related other " + " ".join(METHODS),
        examples,
    )


if __name__ == "__main__":
    main()
