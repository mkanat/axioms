"""Compare the paper's predictions from two statements with static token metrics."""

from __future__ import annotations

import argparse
from collections import Counter
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from typing import TYPE_CHECKING

from ai.inference.experiments.behavior.failed.judgments.analyze import possible, read
from ai.inference.experiments.behavior.failed.judgments.words import (
    FRESH,
    WORDS,
    questions,
)
from ai.inference.experiments.compression.tokens.experiment import checkpoint
from ai.inference.experiments.compression.tokens.learn import rows
from ai.inference.experiments.compression.tokens.reduce import distances, integer_rows

if TYPE_CHECKING:
    from ai.inference.experiments.behavior.failed.judgments.analyze import Displays
    from ai.inference.experiments.behavior.failed.judgments.words import Question
    from ai.inference.experiments.compression.tokens.reduce import Rows


def cosine_ranks(data: Rows) -> list[int]:
    """Compare exact cosines, with smaller ranks indicating closer tokens."""
    # c * |c| increases strictly with c and needs no square roots.
    values = []
    for a, b in combinations(integer_rows(data), 2):
        dot = sum(x * y for x, y in zip(a, b, strict=True))
        norm = sum(x * x for x in a) * sum(y * y for y in b)
        values.append(Fraction(-dot * abs(dot), norm))
    rank = {v: i for i, v in enumerate(sorted(set(values)))}
    return [rank[v] for v in values]


type Forecasts = dict[Question, dict[str, str]]


def _infer(q: Question, other: list[Question], source: Displays) -> str | None:
    """Ask for the other two judgments. Never consult the target."""
    stable: dict[str, str] = {}
    for premise in other:
        if premise[0] == q[0]:
            raise ValueError("Target in premises")
        first, second = source[premise]
        if first != second or first == "abstain":
            return None
        stable[premise[0]] = first
    allowed = possible(q, stable[q[1]], stable[q[2]])
    return allowed[0] if len(allowed) == 1 else None


def forecasts(
    words: tuple[str, ...],
    data: Rows,
    source: Displays,
    *,
    require_repeat: Displays | None = None,
) -> Forecasts:
    """Fix all predictions before scoring them against either target wording."""
    euclidean, cosine = distances(data), cosine_ranks(data)
    pairs = {frozenset(p): i for i, p in enumerate(combinations(words, 2))}
    result: Forecasts = {}
    for triple in combinations(words, 3):
        group = questions(*triple)
        for q in group:
            other = [p for p in group if p != q]
            if require_repeat is not None and any(
                source[p] != require_repeat[p] for p in other
            ):
                continue
            answer = _infer(q, other, source)
            if answer is None:
                continue
            a, b, c = q
            i, j = pairs[frozenset((a, b))], pairs[frozenset((a, c))]
            predicted = {"rule": answer}
            for method, d in [("euclidean", euclidean), ("cosine", cosine)]:
                predicted[method] = b if d[i] < d[j] else c if d[j] < d[i] else "equal"
            result[q] = predicted
    return result


def evaluate(
    predicted: Forecasts, original: Displays, repeat: Displays
) -> Counter[str]:
    """Score the first wording, the second wording and all four displays."""
    result: Counter[str] = Counter(n=len(predicted))
    for q, methods in predicted.items():
        for kind, answer in methods.items():
            hits = (answer, answer)
            first = original[q] == hits
            second = repeat[q] == hits
            result[kind + "_first"] += first
            result[kind + "_second"] += second
            result[kind + "_both"] += first and second
    return result


def main() -> None:
    """Compare three predictions using the archived choices from both prompts."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directories", type=Path, nargs="+")
    parser.add_argument(
        "--answers",
        type=Path,
        default=Path(__file__).parents[2] / "behavior" / "failed" / "judgments",
    )
    args = parser.parse_args()
    for words, first, second in [
        (WORDS, "answers", "paraphrase"),
        (FRESH, "fresh", "fresh-paraphrase"),
    ]:
        observed = read(args.answers / f"{first}.csv", words)
        repeat = read(args.answers / f"{second}.csv", words)
        for path in args.directories:
            table, _ = checkpoint(path, words)
            original, again = observed[path.name], repeat[path.name]
            forecasts_all = forecasts(words, rows(table), original)
            stable = forecasts(words, rows(table), original, require_repeat=again)
            for condition, subset in [
                ("all", forecasts_all),
                ("same premises", stable),
            ]:
                strict = {q: x for q, x in subset.items() if x["rule"] != "equal"}
                for group, targets in [("any", subset), ("word", strict)]:
                    print(
                        first,
                        path.name,
                        condition,
                        group,
                        dict(evaluate(targets, original, again)),
                    )


if __name__ == "__main__":
    main()
