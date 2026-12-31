"""Check whether the Meaning and Mobility cycle adds independent evidence."""

from __future__ import annotations

import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from functools import cache
from multiprocessing import get_context
from typing import TYPE_CHECKING

from . import data
from .english.samples import samples
from .reciprocity import ROUNDS, Run, borrow, edges, observed, similarity
from .score import RESULTS, save
from .similarity import dictionary, exams, panels

if TYPE_CHECKING:
    from collections.abc import Iterator

    from .data import Rows
    from .english.constraints import Lists
    from .reciprocity import Masks, Pairs
    from .score import Values

type Task = tuple[str, str, list[tuple[str, ...]], dict[str, list[tuple[str, ...]]]]
type States = dict[tuple[str, str, int], dict[str, int]]
type Table = list[tuple[str | int, ...]]
LEVELS = ("unanimous", "replay", "strict", "all")
HEADERS = {
    "rivals": "recipient donor opportunities hits alternatives mean_fraction higher equal",
    "steps": "confidence rule step selected changed new_pairs unanimous swapped cells offers hits possible",
    "donors": "confidence step eligible exact proposals hits rival_proposals rival_hits rate_sum rival_rate_sum",
    "choices": "confidence rule step test groups credits",
    "pairs": "confidence step a b votes offers hits examples",
}
lexicon = cache(dictionary)


def parts(sample: str, panel: str) -> list[Rows]:
    """Remove one more whole training group for each stability check."""
    if sample.isdigit():
        ex = samples()[int(sample)]
        return [
            [r for e in ex if e.fold == k for r in e.sentences]
            for k in range(5)
            if k != int(panel[1])
        ]
    train, _ = data.divide(data.SOURCE, panel)
    return [
        [r.line for r in train if r.fold == k] for k in range(5) if k != int(panel[1])
    ]


def credit(yes: list[float], no: list[float]) -> float:
    """Mean of every positive versus negative comparison with half credit for ties."""
    negative = sorted(no)
    return sum(bisect_left(negative, s) + bisect_right(negative, s) for s in yes) / (
        2 * len(yes) * len(no)
    )


def questions(
    run: Run, docs: dict[str, Rows], lex: dict[str, Lists]
) -> Iterator[tuple[str, str, list[str], list[str]]]:
    """Reproduce the first experiment's groups without access to predictions."""
    pages, novel = exams(run.model, docs)
    tests = {**lex, "novel": novel}
    held = Counter(w for doc in docs.values() for r in doc for w in r)
    for _, _, _, group in run.model.groups:
        eligible = sorted(group & run.pool.keys())
        for name, labels in tests.items():
            inventory = labels if name in lex else pages
            words = [w for w in eligible if w in inventory]
            bins: dict[tuple[int, int], list[str]] = defaultdict(list)
            for w in words:
                bins[
                    (
                        run.counts[w].bit_length(),
                        0 if name in lex else held[w].bit_length(),
                    )
                ].append(w)
            for x in words:
                tags = labels.get(x, set())
                if not tags:
                    continue
                for choices in bins.values():
                    if len(choices) < 2:
                        continue
                    pos = [
                        y
                        for y in choices
                        if y != x and not tags.isdisjoint(labels.get(y, set()))
                    ]
                    neg = [
                        y
                        for y in choices
                        if y != x and tags.isdisjoint(labels.get(y, set()))
                    ]
                    if pos and neg:
                        yield name, x, pos, neg


def score(
    run: Run, states: States, docs: dict[str, Rows], lex: dict[str, Lists]
) -> Iterator[Values]:
    """Reuse scores on identical rows across rounds and keep test questions fixed."""
    unique: list[Masks] = []
    keys = {}
    for key, state in states.items():
        if state not in unique:
            unique.append(state)
        keys[key] = unique.index(state)
    totals: dict[str, list[float]] = {
        name: [0.0] * len(unique) for name in (*lex, "novel")
    }
    groups: Counter[str] = Counter()
    for name, x, pos, neg in questions(run, docs, lex):
        groups[name] += 1
        for i, row in enumerate(unique):
            a = row[x]
            totals[name][i] += credit(
                [similarity(a, row[y]) for y in pos],
                [similarity(a, row[y]) for y in neg],
            )
    for key, i in keys.items():
        for name, values in totals.items():
            yield (*key, name, groups[name], f"{values[i]:.9f}")


def donations(run: Run) -> Lists:
    """Collect original recipient positions once, respecting the blocked columns."""
    sources: Lists = defaultdict(set)
    for w, row in run.model.rows[0].items():
        for p in row:
            sources[p[2:]].add(p[:2] + w)
    return sources


def donor_rate(
    x: str, donor: str, sources: Lists, blocked: set[str], target: Pairs
) -> tuple[int, int]:
    """Count opportunities and confirmations for a single donor."""
    proposed = {
        (x, p[2:]) if p[0] == "+" else (p[2:], x)
        for p in sources[donor] - sources[x]
        if p[:2] + x not in blocked
    }
    return len(proposed), len(proposed & target)


def donor_check(run: Run, pairs: Pairs, sources: Lists, target: Pairs) -> Values:
    """Compare recipients given either the selected or a similarly frequent donor."""
    n = exact = offers = hits = other = confirmed = 0
    rates = baseline = 0.0
    for a, b in sorted(pairs):
        for x, y in ((a, b), (b, a)):
            options = run.pool[x] - {y}
            if not options:
                continue
            z = min(options, key=lambda w: (abs(run.counts[w] - run.counts[y]), w))
            (m, h), (k, j) = (
                donor_rate(x, donor, sources, run.model.blocked, target)
                for donor in (y, z)
            )
            if m and k:
                n += 1
                exact += int(run.counts[y] == run.counts[z])
                offers += m
                hits += h
                other += k
                confirmed += j
                rates += h / m
                baseline += j / k
    return n, exact, offers, hits, other, confirmed, f"{rates:.9f}", f"{baseline:.9f}"


def pair_checks(run: Run, step: int, pairs: Pairs, target: Pairs) -> Iterator[Values]:
    """Show training-only proposals from each newly accepted pair separately."""
    for a, b in sorted(pairs):
        proposed = edges(borrow(run.model.rows[0], {(a, b)}, run.model.blocked))
        hits = sorted(proposed & target)
        yield (
            step,
            a,
            b,
            run.votes[(a, b)],
            len(proposed),
            len(hits),
            ",".join(" ".join(pair) for pair in hits[:3]) or "-",
        )


def rivals(run: Run, pairs: Pairs, sources: Lists, target: Pairs) -> Iterator[Values]:
    """Compare each direction with eligible donors of roughly the same frequency."""
    for a, b in sorted(pairs):
        for x, y in ((a, b), (b, a)):
            m, h = donor_rate(x, y, sources, run.model.blocked, target)
            counts = run.counts
            other = [
                donor_rate(x, z, sources, run.model.blocked, target)
                for z in sorted(run.pool[x] - {y})
                if counts[y] <= 2 * counts[z] and counts[z] <= 2 * counts[y]
            ]
            rates = [j / k for k, j in other if k]
            if m and rates:
                yield (
                    x,
                    y,
                    m,
                    h,
                    len(rates),
                    f"{sum(rates) / len(rates):.9f}",
                    sum(r > h / m for r in rates),
                    sum(r == h / m for r in rates),
                )


def audit(run: Run, target: Pairs, tables: dict[str, Table]) -> States:
    """Keep training separate from all checks against the withheld contacts."""
    states: States = {("start", "aligned", 0): run.initial}
    sources = donations(run)
    for level in LEVELS:
        for rule in ("chain", "observed", "shuffled"):
            previous = set()
            used = set()
            for step, (state, selected, applied, fresh) in enumerate(
                run.cycle(rule, level), 1
            ):
                key = level, rule, step
                states[key] = state
                tables["steps"].append(
                    (
                        *key,
                        len(selected),
                        len(selected - previous),
                        len(selected - used),
                        sum(run.votes[p] == 4 for p in selected),
                        len(selected - applied),
                        sum(v.bit_count() for v in state.values()),
                        len(fresh),
                        len(fresh & target),
                        len(target),
                    )
                )
                if rule == "chain":
                    tables["donors"].append(
                        (level, step, *donor_check(run, selected, sources, target))
                    )
                    if level != "all":
                        tables["pairs"].extend(
                            (level, *r)
                            for r in pair_checks(run, step, selected - used, target)
                        )
                    if level == "unanimous" and step == 1:
                        tables["rivals"].extend(rivals(run, selected, sources, target))
                previous = selected
                used.update(selected)
    return states


def measure(task: Task) -> dict[str, Table]:
    """Run all variants on the same training sample and score fixed alternatives."""
    sample, panel, train, docs = task
    inner = parts(sample, panel)
    if Counter(train) != Counter(r for part in inner for r in part):
        raise ValueError("Training partition mismatch")
    run = Run.learn(train, inner)
    target = observed([r for doc in docs.values() for r in doc]) - observed(train)
    tables: dict[str, Table] = {name: [] for name in HEADERS}
    states = audit(run, target, tables)
    if len(states) != 1 + 3 * len(LEVELS) * ROUNDS:
        raise ValueError("Missing round")
    tables["choices"].extend(
        score(run, states, docs, lexicon() if sample.isdigit() else {})
    )
    return {name: [(sample, panel, *r) for r in rows] for name, rows in tables.items()}


def main() -> None:
    """Save fold-level counts for independent comparison."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, default=4)
    args = parser.parse_args()
    lexicon()
    with ProcessPoolExecutor(
        max_workers=args.jobs, mp_context=get_context("fork")
    ) as pool:
        tables = list(pool.map(measure, panels()))
    for name, header in HEADERS.items():
        save(
            RESULTS / f"reciprocity-{name}.tsv",
            "sample panel " + header,
            (row for table in tables for row in table[name]),
        )


if __name__ == "__main__":
    main()
