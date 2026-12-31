"""Audit continuation changes when the final origin stays put or is split."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from contextlib import ExitStack
from typing import TYPE_CHECKING, NamedTuple

from ai.training.unspaced_rewrite import edge_books, edge_next, edge_right, edges
from ai.training.unspaced_rewrite.learn import WORK
from ai.training.wordspaces import run

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.unspaced_rewrite.cuts import Divisions


def origin(before: run.Row, after: run.Row, reference: run.Row) -> str:
    """Compare the last two units and check the final division against the answer."""
    if before[-2:] == after[-2:]:
        return "unchanged"
    if before[-1] == after[-1]:
        return "penultimate"
    return "final.exact" if after[-2:] == reference[-2:] else "final.other"


def first(answers: list[bytes], target: bytes, policy: Divisions) -> float:
    """Divide each tied answer once, keeping the original credit per candidate."""
    hits = 0
    for word in answers:
        at = policy.get(word.decode("ascii"), len(word))
        hits += word[:at] == target
    return hits / len(answers)


class Trial(NamedTuple):
    """Record the altered prompt and decisions under the four training choices."""

    before: run.Row
    after: run.Row
    gold: run.Row
    answer: bytes
    choices: list[list[bytes]]


def samples(part: str, panel: str, policy: Divisions) -> Iterator[Trial]:
    """Check alignment of all reports with the same set of prefixes."""
    root = WORK / part / "next"
    initial = run.projected(root / f"{panel}.initial")
    corrected = edge_next.divide(run.projected(root / f"{panel}.initial"), policy)
    reference = run.projected(root / f"{panel}.given")
    with ExitStack() as stack:
        targets = stack.enter_context((root / f"{panel}.answers").open("rb"))
        predictions = [
            stack.enter_context((root / f"{panel}.{name}.tsv").open("rb"))
            for name in (
                "initial-initial",
                "initial-right",
                "right-initial",
                "right-right",
            )
        ]
        prompts = zip(initial, corrected, reference, strict=True)
        trials = zip(prompts, targets, *predictions, strict=True)
        for (before, after, gold), target, *lines in trials:
            choices = [line.split(b"\t")[-1].split() for line in lines]
            yield Trial(before, after, gold, target.strip(), choices)


def explain(part: str, panel: str) -> None:
    """Separate the effects of changing the origin, inventory and answer itself."""
    policy = edge_right.read(part)[0]
    counts: Counter[str] = Counter()
    sums: dict[str, list[float]] = defaultdict(lambda: [0.0] * 5)
    examples: set[int] = set()
    for i, (before, after, gold, answer, choices) in enumerate(
        samples(part, panel, policy)
    ):
        key = origin(before, after, gold)
        if key == "unchanged" and (
            choices[0] != choices[1] or choices[2] != choices[3]
        ):
            raise ValueError("Changing earlier units altered the same origin")
        values = [1 / len(options) if answer in options else 0.0 for options in choices]
        values.append(first(choices[0], answer, policy))
        for group in (key, "total"):
            counts[group] += 1
            for j, v in enumerate(values):
                sums[group][j] += v
        if part == edge_books.PART and key == "final.exact":
            sign = int(values[3] - values[0])
            if (
                sign
                and sign not in examples
                and len(choices[0]) == len(choices[3]) == 1
            ):
                print(
                    "Prompt",
                    panel,
                    i + 1,
                    before[-2:],
                    after[-2:],
                    choices[0],
                    choices[3],
                    answer,
                )
                examples.add(sign)
    print(part, panel, "N initial prompt train both answer-only delta")
    for group, n in counts.items():
        scores = sums[group]
        print(group, n, *(f"{x:.4f}" for x in scores), f"{scores[3] - scores[0]:+.4f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--books", action="store_true")
    args = parser.parse_args()
    for split in edge_next.PANELS:
        explain(edge_books.PART if args.books else edges.PART, split)
