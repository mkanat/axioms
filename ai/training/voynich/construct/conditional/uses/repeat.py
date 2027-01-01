"""Check consistency across three distinct batches of training books."""

from __future__ import annotations

from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from typing import TYPE_CHECKING

from ai.training.senses.scale import Stream
from ai.training.voynich.construct.conditional.corpus import load, rows
from ai.training.voynich.construct.data import MAIN
from ai.training.voynich.construct.score import save

from .questions import questions
from .run import OUT, RULES, learn_books, sixths, solve, summarize

if TYPE_CHECKING:
    from ai.training.voynich.construct.score import Values

    from .questions import Question
    from .run import Answer


def supports(stream: Stream, q: Question, result: Answer) -> bool:
    """Require joint alternatives in common for each proposed pair of uses."""
    if len(result) != 1:
        return False
    bits = [
        stream.profile(u.word, {-1: u.frame[0], 1: u.frame[1]}).joint for u in q.uses
    ]
    a, b, c = ((1, 2, 3), (2, 1, 3), (3, 1, 2))[result[0]]
    return bool(bits[0] & bits[a] and bits[b] & bits[c])


def repeat(batch: int) -> tuple[list[Values], list[list[Answer]], list[bool]]:
    """Keep questions identical and training book identifiers disjoint."""
    tests = questions()
    excluded = {row for p in MAIN for row in rows(load("large", p)[1]) if len(row) >= 5}
    stream = Stream({u.frame for q in tests for u in q.uses})
    size = learn_books(stream, excluded, batch)
    counts: list[Values] = [(batch, *size, *r) for r in summarize(tests, stream)]
    answers = [solve(q, stream) for q in tests]
    both = [
        supports(stream, q, w[RULES.index("joint")])
        for q, w in zip(tests, answers, strict=True)
    ]
    return counts, answers, both


def sensitivity(
    tests: list[Question], answers: list[list[list[Answer]]]
) -> list[Values]:
    """Compare all three book runs per spelling, and remove the largest contributor."""
    result: list[Values] = []
    for subset in ("all", "apart"):
        for label in ("base", "separate"):
            size: Counter[str] = Counter()
            differences: Counter[str] = Counter()
            for i, q in enumerate(tests):
                if subset == "apart" and not q.apart:
                    continue
                word = q.uses[0].word
                size[word] += 18
                differences[word] += sum(
                    sixths(run[i][RULES.index("together")])
                    - sixths(run[i][RULES.index(label)])
                    for run in answers
                )
            most = max(size, key=lambda w: (differences[w], w))
            result.append(
                (
                    subset,
                    label,
                    len(size),
                    sum(v > 0 for v in differences.values()),
                    sum(v < 0 for v in differences.values()),
                    differences.total(),
                    size.total(),
                    f"{sum(differences[w] / n for w, n in size.items()) / len(size):.9f}",
                    most,
                    differences[most],
                    size[most],
                )
            )
    return result


def main() -> None:
    """Abstain unless every batch agrees independently."""
    with ProcessPoolExecutor(max_workers=3, mp_context=get_context("fork")) as pool:
        runs = list(pool.map(repeat, range(3)))
    save(
        OUT / "replicate.tsv",
        "batch rows words omitted fold subset rule n sixths unique right changed gain loss won lost spellings macro_sum moved_spellings",
        (r for table, _, _ in runs for r in table),
    )
    tests = questions()
    save(
        OUT / "sensitivity.tsv",
        "subset comparison words better worse delta units macro_delta largest delta_largest units_largest",
        sensitivity(tests, [a for _, a, _ in runs]),
    )
    output: list[Values] = []
    for name in ("separate", "intersection", "joint", "both", "reverse", "cross"):
        index = RULES.index("joint" if name in {"both", "cross"} else name)
        for fold in MAIN:
            for group in ("all", "apart"):
                items = [
                    i
                    for i, q in enumerate(tests)
                    if q.fold == fold and (group == "all" or q.apart)
                ]
                chosen = []
                for i in items:
                    votes = {pred[i][index] for _, pred, _ in runs}
                    if name == "cross":
                        votes.update(
                            pred[i][RULES.index("separate")] for _, pred, _ in runs
                        )
                    if (
                        len(votes) == 1
                        and len(next(iter(votes))) == 1
                        and (
                            name not in {"both", "cross"}
                            or all(yes[i] for _, _, yes in runs)
                        )
                    ):
                        chosen.append(i)
                score = sum(runs[0][1][i][index] == (0,) for i in chosen)
                baseline = sum(
                    sixths(pred[i][RULES.index("separate")])
                    for _, pred, _ in runs
                    for i in chosen
                )
                output.append(
                    (
                        name,
                        fold,
                        group,
                        len(items),
                        len(chosen),
                        score,
                        len({tests[i].uses[0].word for i in chosen}),
                        baseline,
                    )
                )
    save(
        OUT / "consensus.tsv",
        "rule fold subset cases answered correct spellings separate_eighteenths",
        output,
    )


if __name__ == "__main__":
    main()
