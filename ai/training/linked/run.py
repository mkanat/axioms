"""Choose the English links by aligning changed words or Collections."""

from __future__ import annotations

import argparse
import itertools
from collections import defaultdict
from fractions import Fraction
from typing import TYPE_CHECKING

from ai.training.corpus.tatoeba import DEST, digest
from ai.training.linked.measure import Reader, observe, required
from ai.training.linked.questions import OUT, read, utterances

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable, Iterator

    from ai.training.linked.questions import Table, Trial, Words

type Scores = dict[str, Fraction]
type Compare = Callable[[Words, Words], Scores]


def needed(rows: Table, questions: list[Trial]) -> set[Words]:
    """Keep just the Masses needed to score every possible pairing."""
    target: set[Words] = set()
    for trial in questions:
        for i, j in itertools.product(trial.prompts, trial.answers):
            a, b = rows[i].words, rows[j].words
            target.update(required(a, b))
            target.update(required(b, a))
    return target


def assignments(rows: Table, trial: Trial, compare: Compare) -> list[Scores]:
    """Enumerate all assignments. For a single prompt each answer stands alone."""
    return [
        sum_scores(rows, trial.prompts, order, compare)
        for order in itertools.permutations(trial.answers, len(trial.prompts))
    ]


def sum_scores(
    rows: Table, left: tuple[int, ...], right: tuple[int, ...], compare: Compare
) -> Scores:
    """Compare complete assignments by summing the two link supports."""
    result: Scores = defaultdict(Fraction)
    for i, j in zip(left, right, strict=True):
        for method, strength in compare(rows[i].words, rows[j].words).items():
            result[method] += strength
    return result


def credit(scores: list[Scores]) -> Scores:
    """Award the labeled assignment a share of first place, counting ties exactly."""
    result: Scores = {}
    for method, target in scores[0].items():
        values = [entry[method] for entry in scores]
        result[method] = (
            Fraction(1, values.count(target)) if max(values) == target else Fraction()
        )
    for name, order in {
        "whole_first": ("interval", "both"),
        "combine": ("contained", "interval", "both"),
        "spell_pieces": ("contained", "pieces"),
        "tie_pair": ("literal", "extra_pair"),
        "tie_shuffled": ("literal", "extra_shuffled"),
    }.items():
        if order[0] not in scores[0]:
            continue
        ranked = [tuple(s[m] for m in order) for s in scores]
        result[name] = (
            Fraction(1, ranked.count(ranked[0]))
            if max(ranked) == ranked[0]
            else Fraction()
        )
    return result


def measure(rows: Table, trials: list[Trial], compare: Compare) -> Iterator[Scores]:
    """Check the literal Mass control at every question."""
    for trial in trials:
        groups = assignments(rows, trial, compare)
        if len({score.get("mass") for score in groups}) != 1:
            raise ValueError("Unequal literal matches")
        yield credit(groups)


def report(
    rows: Table,
    part: str,
    seed: int,
    compare: Compare,
    name: str,
) -> None:
    """Write exact credits and report first choices by panel."""
    trials = read(part, seed)
    panels: dict[str, list[Scores]] = defaultdict(list)
    target = OUT / f"{name}-{part}-{seed}.tsv"
    with target.open("w", encoding="utf-8") as output:
        methods: tuple[str, ...] = ()
        for i, (trial, scores) in enumerate(
            zip(trials, measure(rows, trials, compare), strict=True)
        ):
            if not methods:
                methods = tuple(scores)
                print("i", "panel", *methods, sep="\t", file=output)
            print(i, trial.panel, *(scores[m] for m in methods), sep="\t", file=output)
            panels[trial.panel].append(scores)
    print(target, digest(target), flush=True)
    print("panel", "N", *methods, sep="\t")
    for panel, records in panels.items():
        values = [
            f"{float(100 * sum(s[m] for s in records) / len(records)):.2f}"
            for m in methods
        ]
        print(panel, len(records), *values, sep="\t", flush=True)


def gaps(words: Words) -> Iterator[Words]:
    """Blank any one or two consecutive positions, retaining both ends."""
    for i in range(len(words)):
        for j in range(i + 1, min(i + 2, len(words)) + 1):
            yield (*words[:i], "", *words[j:])


def screen(source: Iterable[str], rows: Table, trials: list[Trial]) -> Iterator[str]:
    """Exclude rows a single interval change away from any evaluation utterance."""
    ids = {uid for t in trials for uid in t.prompts + t.answers}
    near = {gap for uid in ids for gap in gaps(rows[uid].words)}
    matched = total = 0
    for line in source:
        total += 1
        words = tuple(line.casefold().split())
        if any(sig in near for sig in gaps(words)):
            matched += 1
        else:
            yield line
    print("Neighbors removed", matched, "of", total, flush=True)


def run(part: str, seeds: list[int], *, screened: bool) -> None:
    """Make observations once, then score replicates separately."""
    rows = utterances(part)
    trials = [t for seed in seeds for t in read(part, seed)]
    target = needed(rows, trials)
    print("Visible Masses and Collections", len(target), flush=True)
    with (DEST / "train.txt").open(encoding="utf-8") as source:
        book = Reader(
            *observe(screen(source, rows, trials) if screened else source, target)
        )
    print("Vocabulary including queried Masses", len(book.vocab) - 2, flush=True)
    for seed in seeds:
        report(rows, part, seed, book.one, "screen" if screened else "score")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=["dev", "test"])
    parser.add_argument("seeds", type=int, nargs="*", default=[0])
    parser.add_argument("--screen", action="store_true")
    args = parser.parse_args()
    run(args.part, args.seeds, screened=args.screen)
