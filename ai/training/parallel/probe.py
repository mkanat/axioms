"""Evaluate independently authored continuations requiring new combinations."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import batched, combinations
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.parallel.align import (
    best,
    candidates,
    complete,
    parse,
    tokenize,
    whole,
)
from ai.training.parallel.compose import compose, mixed
from ai.training.parallel.controls import contiguous, fresh, words
from ai.training.parallel.run import BROWN, Results, rows

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.parallel.align import Row


def coverage(history: list[Row], prefix: Row, answer: Row) -> int:
    """Fewest extra rows needed to make all answer words available."""
    required = set(words(answer)) - set(words(prefix))
    records = [set(words(row)) for row in history]
    for n in range(len(records) + 1):
        if any(required <= set().union(*subset) for subset in combinations(records, n)):
            return n
    raise ValueError("Answer uses an unavailable word.")


def methods(
    history: list[Row], prefix: Row, *, controls: bool = False
) -> dict[str, list[Row]]:
    """Predict from the visible part only."""
    _, _, base = complete(history, prefix)
    outputs = {name: base[name] for name in ("order", "reuse", "pair")}
    outputs["copy"] = contiguous(history, prefix)[1]
    outputs["whole"] = whole(history, prefix, base["pair"])
    outputs.update(compose(history, prefix, controls=controls))
    if controls:
        outputs.update(mixed(history, prefix))
    return outputs


def trial(
    line: str, pos: int, plain: set[str], *, examples: bool
) -> tuple[str, int, dict[str, dict[str, Fraction]]]:
    """Score one row and compare against the corresponding regular case."""
    kind, text, expected = line.split("\t")
    history, prefix = parse(text, BROWN)
    outputs = methods(history, prefix, controls=True)
    singles = [methods([row], prefix, controls=True) for row in history]
    target = tokenize(expected)
    group = kind.rsplit("_", 1)[-1]
    if group != ("plain" if pos % 2 else "exception"):
        raise ValueError("Missing plain/exception pair.")
    if len(words(target)) < 2 or not fresh(history, prefix, target):
        raise ValueError("Each ending needs a new sequence of two or more words.")
    count = coverage(history, prefix, target)
    if group == "plain":
        plain.clear()
        plain.update(m for m, choices in outputs.items() if choices == [target])
    if examples:
        print(pos, kind, "required", count, text, "expected", expected)
    scores: dict[str, dict[str, Fraction]] = {}
    for name, choices in outputs.items():
        hit = choices == [target]
        scores[name] = {
            "covered": Fraction(bool(choices)),
            "tied": Fraction(len(choices) > 1),
            "first": Fraction(
                sum(a[:1] == target[:1] for a in choices), len(choices) or 1
            ),
            "full": Fraction(target in choices, len(choices) or 1),
            "unique": Fraction(hit),
            "needs_multiple": Fraction(
                hit and all(target not in one[name] for one in singles)
            ),
            "both_unique": Fraction(hit and name in plain and group == "exception"),
        }
        if examples:
            print(name, " / ".join(map(" ".join, choices)))
    return group, count, scores


def cuts(corpus: str, split: str) -> Iterator[tuple[str, list[Row], Row, Row]]:
    """Try every visible boundary meeting the original signed criterion."""
    for index, (doc, history, first, rest) in enumerate(rows(corpus, split), 1):
        row = first + rest
        for end in range(3, len(row) + 1):
            prefix = row[:end]
            if any(
                sum(
                    x == y
                    for x, y in zip(
                        reversed(prefix), reversed(earlier[:i]), strict=False
                    )
                )
                >= 3
                for earlier in history
                for i, anchor in enumerate(earlier, 1)
                if anchor == prefix[-1]
            ):
                yield f"{doc}#{index}", history, prefix, row[end:]


def ablation(history: list[Row], prefix: Row, target: Row) -> None:
    """After a multi-record success, try all subsets of the eight prior rows."""
    results: dict[str, list[tuple[int, ...]]] = defaultdict(list)
    positions = range(1, len(history) + 1)
    for size in range(len(history) + 1):
        for indices in combinations(positions, size):
            visible = [history[i - 1] for i in indices]
            for name, answers in methods(visible, prefix, controls=True).items():
                if answers == [target]:
                    results[name].append(indices)
    for name, subsets in results.items():
        common = [i for i in positions if all(i in group for group in subsets)]
        print(
            name,
            "unique hits under deletion",
            len(subsets),
            "of",
            2 ** len(history),
            "smallest successful subset",
            subsets[0],
            "present in all",
            common,
        )


def paired_controls(content: str) -> Counter[str]:
    """For a shared history, remove each partner's chosen row in turn."""
    counts: Counter[str] = Counter()
    for pair in batched(content.splitlines(), 2):
        trials = []
        for line in pair:
            _, text, expected = line.split("\t")
            history, prefix = parse(text, BROWN)
            chosen = {
                m.index for m in best(list(candidates(history, prefix)), ordered=True)
            }
            choices = compose(history, prefix)["links"]
            target = tokenize(expected)
            counts["query_only_word"] += bool(
                set(words(target)) - set().union(*map(words, history))
            )
            trials.append((history, prefix, target, chosen, choices))
        counts["same_answers"] += set(trials[0][-1]) == set(trials[1][-1])
        for i, (history, prefix, target, chosen, _) in enumerate(trials):
            earlier, _, alternate, rival, _ = trials[1 - i]
            if (
                history != earlier
                or chosen == rival
                or len(chosen) != 1
                or len(rival) != 1
            ):
                continue
            counts["eligible"] += 1
            for name, dropped in (("selected", chosen), ("competing", rival)):
                subset = [row for j, row in enumerate(history) if j not in dropped]
                answers = compose(subset, prefix)["links"]
                counts[name + "_removed_correct"] += answers == [target]
                counts[name + "_removed_alternate"] += answers == [alternate]
                counts[name + "_removed_both"] += (
                    target in answers and alternate in answers
                )
    return counts


def ordinary(corpus: str, split: str, *, examples: bool, scan: bool) -> None:
    """Score continuation and its first two words on independent prose trials."""
    full = Results()
    pairs = Results()
    separate = Results()
    novel = Results()
    combined = Results()
    trials = cuts(corpus, split) if scan else rows(corpus, split)
    for doc, history, prefix, target in trials:
        outputs = methods(history, prefix)
        full.add(history, prefix, target, outputs)
        if len(words(target)) >= 2 and fresh(history, prefix, target):
            novel.add(history, prefix, target, outputs)
            if set(target) <= set(prefix).union(*history):
                if coverage(history, prefix, target) >= 2:
                    combined.add(history, prefix, target, outputs)
                if examples and any(target in choices for choices in outputs.values()):
                    hits = [
                        name for name, choices in outputs.items() if target in choices
                    ]
                    print(
                        "full", doc, len(prefix), prefix[-5:], target, hits, flush=True
                    )
                    if coverage(history, prefix, target) >= 2:
                        ablation(history, prefix, target)
        pair = target[:2]
        if len(words(pair)) != 2:
            continue
        short = {k: [r[:2] for r in ends] for k, ends in outputs.items()}
        pairs.add(history, prefix, pair, short)
        if not fresh(history, prefix, pair) or not set(pair) <= set(prefix).union(
            *history
        ):
            continue
        pairs.totals["possible_fresh"] += 1
        if coverage(history, prefix, pair) >= 2:
            separate.add(history, prefix, pair, short)
        if examples and any(pair in choices for choices in short.values()):
            hits = [name for name, choices in short.items() if pair in choices]
            print("first two", doc, len(prefix), prefix[-5:], pair, hits)
    full.show(f"{corpus} {split} all")
    novel.show(f"{corpus} {split} novel full, at least two words")
    combined.show(f"{corpus} {split} novel full, visible and needing two or more rows")
    pairs.show(f"{corpus} {split} first two tokens alphabetic")
    separate.show(f"{corpus} {split} first two words from two other rows")


def main() -> None:
    """Score three panels, split the pairs and test each row in isolation."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--examples", action="store_true")
    parser.add_argument("--corpus", choices=("brown", "books", "wiki"))
    parser.add_argument("--split", choices=("dev", "test"), default="dev")
    parser.add_argument("--scan", action="store_true", help="try all strong prefixes")
    parser.add_argument(
        "--mixed",
        action="store_true",
        help="run the two panels mixing new input with earlier facts",
    )
    args = parser.parse_args()
    if args.corpus:
        ordinary(args.corpus, args.split, examples=args.examples, scan=args.scan)
        return
    totals: dict[str, Counter[int]] = defaultdict(Counter)
    score: dict[str, dict[str, dict[str, Fraction]]] = {}
    panels = ("novel_d", "novel_e") if args.mixed else ("novel_a", "novel_b", "novel_c")
    for panel in panels:
        content = Path(__file__).with_name(panel + ".tsv").read_text(encoding="utf-8")
        print(panel, "links controls", dict(paired_controls(content)))
        plain: set[str] = set()
        if args.examples:
            print(panel)
        for pos, line in enumerate(content.splitlines(), 1):
            group, count, values = trial(line, pos, plain, examples=args.examples)
            multiple = "multiple" if count >= 2 else "at most one"
            for label in (
                "all",
                panel,
                group,
                panel + " " + group,
                multiple,
                multiple + " " + group,
            ):
                totals[label][count] += 1
                if label not in score:
                    score[label] = defaultdict(lambda: defaultdict(Fraction))
                for name, counts in values.items():
                    for key, result in counts.items():
                        score[label][name][key] += result
    for label, counts in totals.items():
        print(label, "trials", counts.total(), "minimum rows", dict(counts))
        print("method covered tied first full unique needs_multiple both_unique")
        for name, values in score[label].items():
            print(name, *(round(float(x), 3) for x in values.values()))


if __name__ == "__main__":
    main()
