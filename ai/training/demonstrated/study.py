"""Score directed changes, with both the interval and the full row as queries."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from typing import TYPE_CHECKING, NamedTuple

from ai.training.demonstrated.alignment import (
    OUT,
    align,
    changed,
    derive,
    distinct,
    extract,
    load,
    narrow,
    ordered,
)
from ai.training.demonstrated.choice import (
    Positions,
    choose,
    combine,
    context,
    proposals,
    rewrite,
    unlinked,
)

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

    from ai.training.demonstrated.alignment import (
        Corpus,
        IDs,
        Pair,
        Seeds,
        Text,
    )
    from ai.training.demonstrated.choice import (
        Context,
        Options,
    )


class Request(NamedTuple):
    """The two sides of a test, never given together to a chooser."""

    source: int
    target: int
    start: int
    span: Context
    desired: Text
    relation: Pair


class Test(NamedTuple):
    """Keep a separate list of all whole-row alternatives for open production."""

    queries: list[Request]
    answers: dict[int, set[Text]]
    labels: set[int]


def panel(corpus: Corpus, labels: list[IDs], *, clean: bool) -> Test:
    """Use the answer only for defining the marked change and the scoring panel."""
    include = distinct if clean else narrow
    queries = []
    answers: dict[int, set[Text]] = defaultdict(set)
    active: set[int] = set()
    for a, b in labels:
        if not changed(corpus.rows[a], corpus.rows[b]):
            continue
        for i, j in ((a, b), (b, a)):
            x, y = corpus.rows[i].text, corpus.rows[j].text
            answers[i].add(y)
            start, u, v = align(x, y)
            if include(u, v):
                active.add(i)
                queries.append(
                    Request(i, j, start, context(x, start, len(u)), v, ordered(u, v))
                )
    return Test(queries, dict(answers), active)


def first(
    positions: Positions, query: Sequence[Request], choices: Options, rule: str
) -> dict[Context, Text]:
    """Make one decision per different visible context."""
    guesses = {}
    for request in query:
        if request.span not in guesses:
            guesses[request.span] = choose(request.span, choices, positions, rule)
    return guesses


class Result(NamedTuple):
    """Record success, coverage and counts of distinct unordered differences."""

    right: int
    offered: int
    correct_types: int
    available: int
    any_types: int
    novel_right: int
    novel_offered: int
    novel_types: int
    novel_available: int
    novel_any_types: int
    mean: float
    groups: float


def outcomes(
    corpus: Corpus,
    seed: Seeds,
    queries: Sequence[Request],
    predicted: dict[Context, Text],
    choices: Options,
) -> Result:
    """Compute a link-weighted result and equal weight per type and per group."""
    stats: Counter[str] = Counter()
    hit: Counter[Pair] = Counter()
    counts: Counter[Pair] = Counter()
    by_group: Counter[int] = Counter()
    grouped: Counter[int] = Counter()
    alternatives: set[Pair] = set()
    possible = {x: {o.replacement for o in v} for x, v in choices.items()}
    for q in queries:
        group = corpus.rows[q.source].group
        new = q.relation not in seed
        answer = predicted[q.span]
        success = answer == q.desired
        grouped[group] += 1
        by_group[group] += success
        counts[q.relation] += 1
        present = q.span.old in possible and q.desired in possible[q.span.old]
        if present:
            alternatives.add(q.relation)
        if success:
            hit[q.relation] += 1
        stats["available"] += present
        stats["correct"] += success
        stats["offered"] += bool(answer)
        if new:
            stats["novel"] += success
            stats["novel_available"] += present
            stats["novel_offered"] += bool(answer)
    return Result(
        stats["correct"],
        stats["offered"],
        len(hit),
        stats["available"],
        len(alternatives),
        stats["novel"],
        stats["novel_offered"],
        len(hit.keys() - seed.keys()),
        stats["novel_available"],
        len(alternatives - seed.keys()),
        100 * sum(hit[k] / n for k, n in counts.items()) / len(counts),
        100 * sum(by_group[k] / n for k, n in grouped.items()) / len(grouped),
    )


def open_results(
    corpus: Corpus, evaluation: Test, choices: Options, positions: Positions, rule: str
) -> tuple[int, ...]:
    """Ask which part should change, accepting any labeled alternative."""
    stats: Counter[str] = Counter()
    changes: set[Pair] = set()
    for source, references in evaluation.answers.items():
        line = corpus.rows[source].text
        action = rewrite(line, choices, positions, rule)
        if action:
            i, x, y = action
            success = line[:i] + y + line[i + len(x) :] in references
            stats["all"] += success
            stats["offered"] += 1
            stats["marked"] += success and source in evaluation.labels
            if success:
                changes.add(ordered(x, y))
    return stats["all"], stats["offered"], stats["marked"], len(changes)


def inputs(
    seeds: Seeds, *, clean: bool, short: bool
) -> Iterator[tuple[str, Options, tuple[str, ...]]]:
    """Hold the primary ranking rule fixed for each alignment control."""
    base = ("signed", "count")
    order = (
        *base,
        "common",
        "letters",
        "reverse",
        "tie",
        "support",
        "joint",
        "separate",
        "unordered",
    )
    table = derive(seeds, 3 if short else 8)
    for level in (0, 1, 2) if short else (0, 1, 2, 3, 4, 8):
        yield (
            f"depth{level}",
            proposals(table, level, clean=clean),
            order if level in {0, 2} else base,
        )
    for mode in ("mass", "mirror", "crossed", "any"):
        variants = derive(seeds, 2 if mode != "any" else 1, mode)
        yield mode, proposals(variants, 2, clean=clean), base
    plain = unlinked(clean=clean)
    yield "unlinked", plain, base
    for level in (0, 2):
        known = proposals(table, level, clean=clean)
        yield f"both{level}", combine(known, plain), base
        yield f"fallback{level}", {**plain, **known}, base


def report(
    corpus: Corpus,
    args: argparse.Namespace,
    seeds: Seeds,
    positions: Positions,
    *,
    clean: bool,
) -> None:
    """Report both panels and preserve denominators under each control."""
    label = args.panel
    tests = {
        "D": panel(corpus, corpus.direct, clean=clean),
        "I": panel(corpus, corpus.indirect, clean=clean),
    }
    tag = "lexical" if clean else "all"
    for key, test in tests.items():
        pairs = {q.relation for q in test.queries}
        new = sum(q.relation not in seeds for q in test.queries)
        print(
            label,
            key,
            tag,
            "directions",
            len(test.queries),
            "new",
            new,
            "types",
            len(pairs),
            "new types",
            len(pairs - seeds.keys()),
            "groups",
            len({corpus.rows[q.source].group for q in test.queries}),
            "whole",
            len(test.answers),
            "relevant",
            len(test.labels),
            flush=True,
        )
    path = OUT / f"rank-{label}-{tag}.tsv"
    with path.open("w", encoding="utf-8") as f:
        keys = ["method", "rule", "test", *Result._fields]
        print(*keys, sep="\t", file=f)
        for name, choices, rules in inputs(seeds, clean=clean, short=args.short):
            for rule in rules:
                for key, test in tests.items():
                    predictions = first(positions, test.queries, choices, rule)
                    result = outcomes(corpus, seeds, test.queries, predictions, choices)
                    print(name, rule, key, *result, sep="\t", file=f, flush=True)
                    if rule in {"signed", "count"}:
                        print(
                            key,
                            tag,
                            name,
                            rule,
                            *result[:10],
                            f"{result.mean:.2f} {result.groups:.2f}",
                            flush=True,
                        )
                    if rule == "signed" and name in {
                        "depth0",
                        "depth1",
                        "depth2",
                        "depth8",
                        "mass",
                        "unlinked",
                        "both2",
                    }:
                        score = open_results(corpus, test, choices, positions, rule)
                        print("open", key, tag, name, *score, flush=True)
    print(path, sha256(path.read_bytes()).hexdigest(), flush=True)


def main() -> None:
    """Build the evidence once before opening any test questions."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("panel", choices=["dev", "test"])
    parser.add_argument("--short", action="store_true")
    args = parser.parse_args()
    OUT.mkdir(exist_ok=True, parents=True)
    book = load("train")
    seeds = extract(book.rows, book.direct)
    print("training", len(book.direct), len(seeds), sum(map(len, seeds.values())))
    index = Positions()
    corpus = load(args.panel)
    for clean in (True, False):
        report(corpus, args, seeds, index, clean=clean)


if __name__ == "__main__":
    main()
