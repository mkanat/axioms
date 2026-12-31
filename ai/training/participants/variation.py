"""Hold the new positions fixed and let the two aligned middle Masses differ."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.participants.complete import (
    expanded_pattern,
    halves,
    inventories,
    locations,
    tests,
)
from ai.training.participants.extract import OUT, intervals
from ai.training.participants.positions import learn, observations, unordered
from ai.training.participants.rewrite import example

if TYPE_CHECKING:
    from ai.training.participants.complete import Counts, Prefix
    from ai.training.participants.positions import Positions

type Changes = tuple[tuple[bytes, bytes], ...]


def counts(
    p: Positions, source: str
) -> tuple[Counter[tuple[bytes, bytes]], Counter[tuple[bytes, bytes]]]:
    """Collect distinct endpoints per ordered pair of different middles."""
    short: dict[tuple[bytes, bytes], set[bytes]] = defaultdict(set)
    long: dict[tuple[bytes, bytes], set[bytes]] = defaultdict(set)
    for _, (x, inside, y) in observations(OUT / f"{source}-train.tsv"):
        parsed = p.origin(inside)
        if not parsed:
            continue
        wide, m = parsed
        if m not in p.narrow or m not in p.wide:
            continue
        if source != "wiki" and unordered(x, y) in p.pairs:
            continue
        if wide:
            long[(x, y)].add(m)
        elif not p.blocked(x):
            short[(x, y)].add(m)
    exchanged: Counter[tuple[bytes, bytes]] = Counter()
    fixed: Counter[tuple[bytes, bytes]] = Counter()
    for (x, y), middles in short.items():
        for tally, order in [(exchanged, (y, x)), (fixed, (x, y))]:
            for n in long.get(order, ()):
                tally.update((m, n) for m in middles if m != n)
    return exchanged, fixed


def proposals(p: Positions) -> Changes:
    """Require two or more distinct exchanges and no unchanged-order pair."""
    exchange, fixed = counts(p, "wiki")
    print(
        "Distinct changes", len(exchange), exchange.total(), len(fixed), fixed.total()
    )
    for (m, n), v in sorted(exchange.items()):
        if v >= 2:
            print("Wiki", m.decode(), n.decode(), v, fixed[(m, n)])
    return tuple(
        sorted(pair for pair, v in exchange.items() if v >= 2 and not fixed[pair])
    )


def rotated(changes: Changes) -> list[Changes]:
    """Rotate the second column, excluding self and known pairs."""
    unique = set(changes)
    all_shifts = []
    for i in range(1, len(changes)):
        shift = tuple(
            (x, changes[(j + i) % len(changes)][1]) for j, (x, _) in enumerate(changes)
        )
        if (
            len(set(shift)) == len(unique)
            and not (unique & set(shift))
            and all(a != b for a, b in shift)
        ):
            all_shifts.append(shift)
    return all_shifts


def repeat(p: Positions, changes: Changes) -> None:
    """Check for the proposed change on fresh endpoints in other collections."""
    for source in ["structured", "pg19", "tatoeba"]:
        exchange, fixed = counts(p, source)
        for m, n in changes:
            print(
                source,
                m.decode(),
                n.decode(),
                exchange[(m, n)],
                fixed[(m, n)],
                exchange[(n, m)],
                fixed[(n, m)],
            )
        print(
            source,
            "rotations",
            [sum(exchange[k] for k in shift) for shift in rotated(changes)],
            flush=True,
        )


def choices(changes: Changes) -> dict[tuple[bool, bytes], set[bytes]]:
    """Index candidate changes by the observed order and middle."""
    by: dict[tuple[bool, bytes], set[bytes]] = defaultdict(set)
    for m, n in changes:
        by[(False, m)].add(n)
        by[(True, n)].add(m)
    return by


def complete(
    visible: Prefix, evidence: Counts, lookup: dict[tuple[bool, bytes], set[bytes]]
) -> list[bytes]:
    """Keep the strongest individual alternative when more than one exists."""
    wide, x, m = visible
    options: Counter[bytes] = Counter()
    for n in lookup.get((wide, m), ()):
        options |= evidence.get((not wide, x, n), Counter())
    best = max(options.values(), default=0)
    return sorted(y for y, v in options.items() if v == best)


def extra(p: Positions, changes: Changes) -> None:
    """Try the proposed substitutions when both ordinary lookups abstain."""
    fold = halves()
    methods = [
        ("exchange", changes),
        ("converse", tuple((b, a) for a, b in changes)),
        *((f"shift_{i}", c) for i, c in enumerate(rotated(changes))),
    ]
    lookups = {name: choices(c) for name, c in methods}
    eligible = {pair for table in lookups.values() for pair in table}
    sizes: Counter[str] = Counter()
    hits: dict[str, float] = defaultdict(float)
    examples: dict[str, Counter[bytes]] = defaultdict(Counter)
    for held in (0, 1):
        after, before = inventories(p, fold, held)
        for q in tests():
            wide, x, m = q.visible
            if (
                fold[q.row] != held
                or (wide, m) not in eligible
                or q.visible in after
                or (not wide, x, m) in before
            ):
                continue
            for method, by in lookups.items():
                answer = complete(q.visible, before, by)
                if answer:
                    sizes[method] += 1
                    if q.span in answer:
                        hits[method] += 1 / len(answer)
                        examples[method][m] += 1
                        print(
                            "Extra", method, q.row, int(wide), x, m, q.span, len(answer)
                        )
        del after, before
    for method, _ in methods:
        print("Additional", method, sizes[method], hits[method], examples[method])


def try_edits(p: Positions, changes: Changes, questions: list[str]) -> None:
    """Explain which aligned middle changes are supported for a sentence."""
    lookup = choices(changes)
    for question in questions:
        print("Input", question)
        text = question.strip().encode()
        matched = False
        for span in intervals(text):
            item = example(p, 0, text, span, require_new=False)
            if item and item.role and item.edges:
                for n in sorted(lookup.get((item.wide, item.word), ())):
                    print(
                        item.word.decode(),
                        "→",
                        n.decode(),
                        item._replace(word=n).display(p, "both"),
                    )
                    matched = True
        if not matched:
            print("No supported change")


def try_prefixes(
    p: Positions, changes: Changes, questions: list[str], held: int
) -> None:
    """Use the new related spellings when the two earlier methods abstain."""
    after, before = inventories(p, halves(), held)
    wide = expanded_pattern(p)
    lookup = choices(changes)
    for question in questions:
        print("Input", question)
        text = question.strip().encode()
        matched = False
        for end, v in locations(p, text, wide):
            expanded, x, m = v
            if end != len(text) or v in after or (not expanded, x, m) in before:
                continue
            answer = complete(v, before, lookup)
            if answer:
                print(
                    "Alternatives", [n.decode() for n in sorted(lookup[(expanded, m)])]
                )
                print("Best continuations", [y.decode() for y in answer])
                matched = True
        if not matched:
            print("No additional continuation")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ask", nargs="+")
    parser.add_argument("--prompt", nargs="+")
    parser.add_argument("--held", type=int, choices=[0, 1], default=0)
    args = parser.parse_args()
    positions = learn()
    proposed = proposals(positions)
    if args.ask:
        try_edits(positions, proposed, args.ask)
    if args.prompt:
        try_prefixes(positions, proposed, args.prompt, args.held)
    if not (args.ask or args.prompt):
        repeat(positions, proposed)
        extra(positions, proposed)
