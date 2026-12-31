"""Ask whether changing the origin helps and whether a simpler pair existed."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.demonstrated.alignment import (
    OUT,
    crossed,
    derive,
    extract,
    load,
    narrow,
)
from ai.training.demonstrated.choice import (
    Context,
    Positions,
    proposals,
    unlinked,
)
from ai.training.demonstrated.study import first, panel

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.demonstrated.alignment import Pair, Seeds, Table, Text
    from ai.training.demonstrated.choice import Options
    from ai.training.demonstrated.study import Request


def no_parallel(positions: Positions, pairs: set[Pair]) -> set[Pair]:
    """Test for *any* pair of raw rows differing in exactly the requested interval."""
    t = positions.table
    rows = [
        tuple(t.words[w] for w in t.text[t.starts[i] : t.starts[i + 1] - 1])
        for i in range(len(t.starts) - 1)
    ]
    seen = set(rows)
    absent: set[Pair] = set()
    for pair in sorted(pairs):
        a, b = sorted(pair, key=positions.uses)
        for p in t.witnesses(t.encode(a), len(a)):
            row = t.row(p)
            text = rows[row]
            end = p + 1 - t.starts[row]
            if text[: end - len(a)] + b + text[end:] in seen:
                break
        else:
            absent.add(pair)
    return absent


type Origins = dict[str, set[int]]


def neighbors(positions: Positions, pairs: Iterable[Pair]) -> Origins:
    """Use single-word correspondences as alternate origins on either side."""
    index = positions.table
    other: Origins = defaultdict(set)
    for a, b in pairs:
        if len(a) == len(b) == 1 and a != b and narrow(a, b):
            other[a[0]].add(index.ids[b[0]])
            other[b[0]].add(index.ids[a[0]])
    return dict(other)


def bridged(positions: Positions, frame: Context, alternate: Origins) -> bool:
    """Look for an occurrence after changing exactly one visible neighbor."""
    left, phrase, right = frame
    data = positions.lookup(phrase)
    i, j = positions.table.encode((left, right))
    width = len(positions.table.words)
    return (
        j in data.right
        and any(k * width + j in data.joint for k in alternate.get(left, ()))
    ) or (
        i in data.left
        and any(i * width + k in data.joint for k in alternate.get(right, ()))
    )


class Predictions(NamedTuple):
    """One decision per visible frame, with or without exchange of a neighbor."""

    answers: dict[Context, Text]
    pending: set[Context]


def resolve(
    spans: set[Context],
    choices: Options,
    positions: Positions,
    alternate: Origins,
    *,
    early: bool,
) -> Predictions:
    """Keep exact joint matches first at both priority settings."""
    result: dict[Context, Text] = {}
    pending: set[Context] = set()
    for frame in spans:
        best: tuple[int, ...] = ()
        answer: Text = ()
        for option in choices.get(frame.old, ()):
            candidate = Context(frame.left, option.replacement, frame.right)
            literal = positions.place(candidate)
            if literal.together:
                answer = option.replacement
                break
            similar = int(bridged(positions, candidate, alternate))
            order = (
                (similar, literal.neighbors) if early else (literal.neighbors, similar)
            )
            if order > best:
                answer = option.replacement
                best = order
        else:
            if answer:
                pending.add(frame)
        result[frame] = answer
    return Predictions(result, pending)


def controls(seed: Seeds) -> Iterator[tuple[str, Options]]:
    """Separate conditional cuts from arbitrary cuts and crossed anchors."""
    linked = derive(seed, 8)
    for level in (0, 1, 2, 3, 4, 8):
        yield f"depth{level}", proposals(linked, level, clean=True)
    for mode in ("mass", "mirror", "any"):
        yield (
            mode,
            proposals(derive(seed, 1 if mode == "any" else 2, mode), 2, clean=True),
        )
    for i in range(5):
        yield f"crossed{i}", proposals(derive(seed, 2, "crossed", i), 2, clean=True)
    yield "unlinked", unlinked(clean=True)


def variations(positions: Positions, table: Table) -> Iterator[tuple[str, Origins]]:
    """Compare direct, recursive, unlinked and reassigned neighbors."""
    yield (
        "direct",
        neighbors(positions, (pair for pair, info in table.items() if not info.depth)),
    )
    yield "recursive", neighbors(positions, table)
    observed = unlinked(clean=False)
    pairs = ((a, o.replacement) for a, values in observed.items() for o in values)
    yield "unlinked", neighbors(positions, pairs)
    for i in range(5):
        yield f"shuffled{i}", neighbors(positions, crossed(table, i))


def outcomes(
    method: str,
    queries: list[Request],
    actual: dict[Context, Text],
    baseline: dict[Context, Text],
    subsets: dict[str, set[Pair]],
) -> None:
    """Track changes on repeated relations and on previously unseen ones."""
    for label, eligible in subsets.items():
        selected = [q for q in queries if q.relation in eligible]
        count: Counter[str] = Counter()
        relations = set()
        for q in selected:
            a, b = actual[q.span], baseline[q.span]
            count["hit"] += a == q.desired
            count["altered"] += a != b
            count["gained"] += a == q.desired and a != b
            count["lost"] += b == q.desired and a != b
            if a == q.desired:
                relations.add(q.relation)
        print(method, label, len(selected), *count.values(), len(relations), flush=True)


def evaluate(
    label: str, qs: list[Request], seed: Seeds, index: Positions, absent: set[Pair]
) -> None:
    """Use direct associations for the cut comparison and two passes for origin tests."""
    table = derive(seed, 2)
    offerings = proposals(table, 2, clean=True)
    direct = first(index, qs, proposals(table, 0, clean=True), "signed")
    eligible = {q.relation for q in qs}
    groups = {
        "all": eligible,
        "new": eligible - seed.keys(),
        "absent": eligible & absent,
    }
    print("types", label, *(len(a) for a in groups.values()))
    for name, choices in controls(seed):
        answers = first(index, qs, choices, "signed")
        outcomes(f"{label}_{name}", qs, answers, direct, groups)
    usual = first(index, qs, offerings, "signed")
    frames = {q.span for q in qs}
    check = resolve(frames, offerings, index, {}, early=False)
    if check.answers != usual:
        raise ValueError("Unexpected change when no origin was exchanged")
    changeable = [q for q in qs if q.span in check.pending]
    print(
        "pending",
        label,
        len(changeable),
        sum(usual[q.span] == q.desired for q in changeable),
    )
    for name, alternatives in variations(index, table):
        for early in (False, True):
            result = resolve(check.pending, offerings, index, alternatives, early=early)
            outcomes(
                f"{label}_{name}_{early}",
                qs,
                usual | result.answers,
                usual,
                {"all": eligible},
            )


def main() -> None:
    """Save the set with no parallel examples for audit."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("panel", choices=["dev", "test"])
    args = parser.parse_args()
    train = load("train")
    seeds = extract(train.rows, train.direct)
    index = Positions()
    evaluation = load(args.panel)
    screens = {
        "D": panel(evaluation, evaluation.direct, clean=True).queries,
        "I": panel(evaluation, evaluation.indirect, clean=True).queries,
    }
    candidates = {q.relation for group in screens.values() for q in group}
    absent = no_parallel(index, candidates - seeds.keys())
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / f"{args.panel}-absent.tsv").open("w", encoding="utf-8") as out:
        for a, b in sorted(absent):
            print(" ".join(a), " ".join(b), sep="\t", file=out)
    for key, tests in screens.items():
        evaluate(key, tests, seeds, index, absent)


if __name__ == "__main__":
    main()
