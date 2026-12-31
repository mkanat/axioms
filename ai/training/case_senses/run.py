"""Test hidden initial-case assignment as a way to choose a continuation."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from itertools import combinations, product
from statistics import median
from typing import TYPE_CHECKING

from ai.training.case_senses.next_word import complete
from ai.training.case_senses.observe import (
    expanded,
    observations,
    panel,
    sample,
    separation,
)
from ai.training.case_senses.readings import report

if TYPE_CHECKING:
    from ai.training.case_senses.observe import Frame, Use, Word

type Delta = Counter[tuple[int, str]]


def counts(word: Word) -> Delta:
    """Return signed neighbor counts for the lower case minus the upper case."""
    diff: Delta = Counter()
    for sign, group in ((1, word.lower), (-1, word.upper)):
        for u in group:
            for side, neighbor in enumerate(u.frame):
                diff[(side, neighbor)] += sign
    return diff


def difference(diff: Delta, u: Frame, v: Frame, side: int) -> int:
    """Compare which frame prefers the lower case given one visible side."""
    return diff[(side, u[side])] - diff[(side, v[side])]


def decision(
    u: Frame, v: Frame, direct: Counter[Frame], delta: Delta, pooled: Delta
) -> dict[str, int]:
    """Compare the given order of right neighbors with their exchange."""
    a, b = u
    c, d = v
    joint = direct[u] + direct[v] - direct[(a, d)] - direct[(c, b)]
    left = difference(delta, u, v, 0)
    right = difference(delta, u, v, 1)
    other_left = difference(pooled, u, v, 0) - left
    other_right = difference(pooled, u, v, 1) - right
    return {
        "joint": joint,
        "case": left * right,
        "joint then case": joint or left * right,
        "other words": other_left * other_right,
        "left": left,
        "right": right,
    }


def evaluate(words: dict[str, Word], pairs: list[tuple[str, str]]) -> None:
    """Compare placement with the true order, keeping abstentions as ties."""
    pooled: Delta = Counter()
    for w in words.values():
        pooled.update(counts(w))
    group_by_word = {x: "high" for x, _ in pairs}
    group_by_word.update({y: "low" for _, y in pairs})
    cases: Counter[str] = Counter()
    marks: dict[str, Counter[str]] = defaultdict(Counter)
    ties: dict[str, Counter[str]] = defaultdict(Counter)
    for spelling, w in words.items():
        group = group_by_word.get(spelling, "")
        delta = counts(w)
        mixed = counts(
            w._replace(
                lower=w.lower[::2] + w.upper[::2],
                upper=w.lower[1::2] + w.upper[1::2],
            )
        )
        joint = Counter(u.frame for u in w.lower + w.upper)
        for name, samples in [
            ("both", product(w.test_lower, w.test_upper)),
            ("lower", combinations(w.test_lower, 2)),
            ("upper", combinations(w.test_upper, 2)),
        ]:
            for first, second in samples:
                u, v = first.frame, second.frame
                if u[0] == v[0] or u[1] == v[1]:
                    continue
                outcomes = decision(u, v, joint, delta, pooled)
                outcomes["mixed"] = difference(mixed, u, v, 0) * difference(
                    mixed, u, v, 1
                )
                unknown = not any(
                    (a, b) in joint for a in (u[0], v[0]) for b in (u[1], v[1])
                )
                subsets = [name, name + " " + group] if group else [name]
                if unknown:
                    subsets += [x + " unseen" for x in subsets]
                for subset in subsets:
                    cases[subset] += 1
                    for rule, result in outcomes.items():
                        marks[subset][rule] += result > 0
                        ties[subset][rule] += result == 0
    for subset, n in sorted(cases.items()):
        print(subset, n)
        for rule, votes in marks[subset].items():
            t = ties[subset][rule]
            print(f"  {rule} {votes}/{t}/{n - votes - t} {(votes + t / 2) / n:.2%}")


def external(words: dict[str, Word], pairs: list[tuple[str, str]]) -> None:
    """Use the publisher's test split to check transfer to further articles."""
    forms = {s: x for x in words for s in (x, x.title())}
    found: dict[str, list[Use]] = defaultdict(list)
    for _, form, use in observations("test", forms):
        found[form].append(use)
    kept = {
        x: w._replace(test_lower=found[x][:1], test_upper=found[x.title()][:1])
        for x, w in words.items()
    }
    print(
        "Publisher test",
        sum(bool(w.test_lower and w.test_upper) for w in kept.values()),
    )
    evaluate(kept, pairs)
    complete(words, found)


def trace(w: Word, words: dict[str, Word]) -> None:
    """Print the signed support and held-out decisions for one word."""
    delta = counts(w)
    pooled: Delta = Counter()
    for other in words.values():
        pooled.update(counts(other))
    joint = Counter(u.frame for u in w.lower + w.upper)
    for group in (w.lower, w.upper):
        print("Training", *group)
    for a, b in product(w.test_lower, w.test_upper):
        u, v = a.frame, b.frame
        if u[0] != v[0] and u[1] != v[1]:
            print(a, b, decision(u, v, joint, delta, pooled))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trace")
    parser.add_argument("--expanded", action="store_true")
    args = parser.parse_args()
    data = sample()
    if args.trace:
        if args.expanded:
            data = expanded(data)
        trace(data[args.trace.lower()], data)
        raise SystemExit
    matching = panel(data)
    for x in sorted(data, key=lambda k: separation(data[k]), reverse=True)[:10]:
        w = data[x]
        print(
            x,
            separation(w),
            *(Counter(u.frame for u in g).most_common(1) for g in (w.lower, w.upper)),
        )
    report(data, matching[:24], "blind")
    report(data, matching[24:48], "replicate")
    used = {x for p in matching[:48] for x in p}
    reserved = {x: w for x, w in data.items() if x not in used}
    fresh = panel(reserved, distinct=True)
    report(data, fresh[:24], "distinct")
    if args.expanded:
        data = expanded(data)
        sizes = [len(w.lower) for w in data.values()]
        print(
            "Uses per case, min / median / max / total",
            min(sizes),
            median(sizes),
            max(sizes),
            sum(sizes),
        )
    evaluate(data, matching)
    complete(
        data,
        {
            k: uses
            for x, w in data.items()
            for k, uses in ((x, w.test_lower), (x.title(), w.test_upper))
        },
    )
    external(data, matching)
