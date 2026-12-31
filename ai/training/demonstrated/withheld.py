"""Withhold every lexical demonstration simultaneously, then reconstruct exchanges."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from itertools import combinations, starmap
from typing import TYPE_CHECKING

from ai.training.demonstrated.alignment import (
    Proof,
    crossed,
    derive,
    distinct,
    extract,
    load,
    narrow,
)
from ai.training.demonstrated.choice import Positions, proposals
from ai.training.demonstrated.study import first, outcomes, panel
from ai.training.rephrase.exchanges import PROFILE, read

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.demonstrated.alignment import Corpus, Pair, Seeds, Table, Text
    from ai.training.demonstrated.study import Request


def withhold(seed: Seeds, *, disjoint: bool) -> Seeds:
    """Remove all pairs of the same lexical kind that we ask about at evaluation."""
    banned = {
        uid
        for pair, witnesses in seed.items()
        if distinct(*pair)
        for example in witnesses
        for uid in example
    }
    if not disjoint:
        return {key: val for key, val in seed.items() if not distinct(*key)}
    while True:
        before = len(banned)
        for witnesses in seed.values():
            for a, b in witnesses:
                if a in banned or b in banned:
                    banned.update((a, b))
        if len(banned) == before:
            break
    result: Seeds = {}
    for key, witnesses in seed.items():
        left = [(a, b) for a, b in witnesses if a not in banned and b not in banned]
        if left:
            result[key] = left
    return result


def common_origin(table: Table, layer: int) -> Table:
    """Propose replacements observed against the same interval in two exchanges."""
    contacts: dict[Text, set[Text]] = defaultdict(set)
    for a, b in table:
        if narrow(a, b):
            contacts[a].add(b)
            contacts[b].add(a)
    sources: Counter[Pair] = Counter()
    for values in contacts.values():
        for a, b in combinations(sorted(values), 2):
            if (a, b) not in table and distinct(a, b):
                sources[(a, b)] += 1
    additions = {k: Proof(layer, n) for k, n in sorted(sources.items())}
    return table | additions


def merged(a: Table, b: Table) -> Table:
    """Keep the earlier, then better supported, of two independent derivations."""
    result = a.copy()
    for key, proof in b.items():
        old = result.get(key)
        if old is None or (proof.depth, -proof.supports) < (old.depth, -old.supports):
            result[key] = proof
    return result


def model(seed: Seeds, targets: set[Pair]) -> Iterator[tuple[str, Table]]:
    """Compare the same interventions with and without reciprocal alignment."""
    base = derive(seed, 0)
    partial = derive(seed, 8)
    for level in (1, 2, 3, 8):
        yield f"depth{level}", {k: p for k, p in partial.items() if p.depth <= level}
    yield "shared0", common_origin(base, 1)
    yield (
        "shared2",
        common_origin({k: p for k, p in partial.items() if p.depth <= 2}, 3),
    )
    linked = {k: p for k, p in partial.items() if p.depth <= 2}
    mass = derive(seed, 2, "mass")
    independent = merged(linked, mass)
    coupled = derive(seed, 2, "combined")
    new = {pair for pair in coupled.keys() - independent.keys() if distinct(*pair)}
    print("coupled_only", len(new), len(new & targets))
    yield "mass", mass
    yield "independent", independent
    yield "only_new", coupled | independent
    yield "only_votes", {k: coupled[k] for k in independent}
    yield "coupled", coupled
    if PROFILE:
        raise ValueError("Use the full unfiltered English rows")
    observed = {(a.x, a.y): Proof(0, a.frames) for a in read()}
    yield "text_anchors", derive(seed, 2, extra=set(observed))
    yield "random_anchors", derive(seed, 2, extra=crossed(observed, 0))
    for mode in ("mirror", "any"):
        yield mode, derive(seed, 1 if mode == "any" else 2, mode)
    for i in range(5):
        yield f"crossed{i}", derive(seed, 2, "crossed", i)
    literal = {
        k: w
        for k, w in seed.items()
        if all("'" not in word for part in k for word in part)
    }
    yield "no_apostrophes", derive(literal, 2)


def budget(
    table: Table, proposals: set[Pair], targets: set[Pair], size: int
) -> tuple[int, float, int]:
    """Account for all ties under the same ordering used to choose an exchange."""
    levels: dict[tuple[int, int], set[Pair]] = defaultdict(set)
    for pair in proposals:
        info = table[pair]
        levels[(info.depth, -info.supports)].add(pair)
    correct = 0
    for key in sorted(levels):
        total = len(levels[key])
        good = len(levels[key] & targets)
        if total > size:
            return (
                correct + max(0, good - (total - size)),
                round(correct + good * size / total, 2),
                correct + min(size, good),
            )
        correct += good
        size -= total
    return correct, float(correct), correct


def examine(
    name: str, withheld: Seeds, recovered: Table, targets: set[Pair], size: int
) -> None:
    """Count distinct corroborated proposals and distinguish evidence depths."""
    proposed = {k for k in recovered if distinct(*k)}
    if proposed & withheld.keys():
        raise ValueError("A lexical link survived withholding")
    hits = proposed & targets
    depths = Counter(recovered[k].depth for k in hits)
    repeated = {k for k in proposed if recovered[k].supports >= 2}
    print(
        "training",
        name,
        len(proposed),
        len(hits),
        len(repeated),
        len(hits & repeated),
        depths[1],
        depths[2],
        len(hits) - depths[1] - depths[2],
        *budget(recovered, proposed, targets, size),
        flush=True,
    )


def run(
    seed: Seeds,
    positions: Positions,
    corpus: Corpus,
    tests: dict[str, list[Request]],
    *,
    disjoint: bool,
) -> None:
    """Compare link evidence alone with the same links checked against English positions."""
    remaining = withhold(seed, disjoint=disjoint)
    targets = {k for k in seed if distinct(*k)}
    prefix = "isolated" if disjoint else "hidden"
    print(
        prefix,
        len(targets),
        sum(len(seed[k]) for k in targets),
        len(remaining),
        sum(map(len, remaining.values())),
        flush=True,
    )
    size = sum(starmap(distinct, derive(remaining, 2)))
    for label, table in model(remaining, targets):
        tag = f"{prefix}_{label}"
        examine(tag, remaining, table, targets, size)
        choices = proposals(table, 8, clean=True)
        for source, queries in tests.items():
            for rule in ("count", "signed"):
                answers = first(positions, queries, choices, rule)
                scores = outcomes(corpus, seed, queries, answers, choices)
                heavy = {
                    k for k, _ in Counter(q.relation for q in queries).most_common(10)
                }
                tail = [q for q in queries if q.relation not in heavy]
                hits = [q for q in queries if answers[q.span] == q.desired]
                later = [q for q in hits if table[q.relation].depth == 2]
                distinct_later = {q.relation for q in later}
                print(
                    "transfer",
                    tag,
                    source,
                    rule,
                    *scores[:5],
                    scores.novel_right,
                    f"{scores.mean:.2f}",
                    f"{scores.groups:.2f}",
                    len(tail),
                    sum(q.relation not in heavy for q in hits),
                    len(later),
                    len(distinct_later),
                    max(Counter(q.relation for q in later).values(), default=0),
                    flush=True,
                )


def main() -> None:
    """Check all held-out references with no indication which exchange is desired."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("panel", choices=["dev", "test"])
    args = parser.parse_args()
    train = load("train")
    seeds = extract(train.rows, train.direct)
    index = Positions()
    evaluation = load(args.panel)
    tests = {
        "D": panel(evaluation, evaluation.direct, clean=True).queries,
        "I": panel(evaluation, evaluation.indirect, clean=True).queries,
    }
    for flag in (False, True):
        run(seeds, index, evaluation, tests, disjoint=flag)


if __name__ == "__main__":
    main()
