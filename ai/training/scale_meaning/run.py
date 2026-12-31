"""Compare positions of two symbols using witnesses from disjoint articles."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from functools import cache
from itertools import combinations
from pathlib import Path
from sys import intern
from typing import TYPE_CHECKING

from ai.training.corpus.prepare import ROOT, number
from ai.training.meaning.run import equal_overlap, overlap, probes, summary

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator

    from ai.training.meaning.run import Probe

SOURCE = ROOT / "wiki"
LIMIT = 32
type Window = tuple[int, str, str, str, str]
type Frame = tuple[str, str]
type Inventory = tuple[set[tuple[str, ...]], set[tuple[str, ...]]]
type Scores = dict[str, Fraction]
type Pairs = dict[tuple[int, int], Scores]


def corpus(
    *, exact: bool = False, pg19: bool = False
) -> Iterator[tuple[int, list[str]]]:
    """Read one paragraph and its fixed article key at a time."""
    key = cache(number)
    source = ROOT / "pg19" if pg19 else SOURCE
    with (
        (source / "train.txt").open(encoding="utf-8") as rows,
        (source / "train.ids").open(encoding="utf-8") as docs,
    ):
        for doc, row in zip(docs, rows, strict=True):
            yield key(doc.strip()), row.split() if exact else row.casefold().split()


def collect(
    wanted: set[str],
    *,
    deduplicate: bool = False,
    exact: bool = False,
    pg19: bool = False,
) -> tuple[dict[str, list[Window]], Counter[int]]:
    """Retain occurrences of the requested Masses. No pair labels are needed."""
    data: dict[str, list[Window]] = {word: [] for word in wanted}
    sizes: Counter[int] = Counter()
    seen: set[int] = set()
    dropped = 0
    for doc, tokens in corpus(exact=exact, pg19=pg19):
        if deduplicate:
            digest = number(" ".join(tokens).casefold())
            if digest in seen:
                dropped += 1
                continue
            seen.add(digest)
        sizes[doc] += len(tokens)
        if wanted.isdisjoint(tokens):
            continue
        origins = [t.casefold() for t in tokens] if exact else tokens
        padded = ["", "", *origins, "", ""]
        for i, word in enumerate(tokens):
            if word in data:
                data[word].append(
                    (
                        doc,
                        intern(padded[i]),
                        intern(padded[i + 1]),
                        intern(padded[i + 3]),
                        intern(padded[i + 4]),
                    )
                )
    if deduplicate:
        print("Repeated paragraphs removed", dropped)
    return data, sizes


def narrow(data: dict[str, list[Window]]) -> set[Frame]:
    """Count distinct central Masses across the whole text until the 33rd.

    Only frames occurring in both article halves could ever contribute.
    """
    seen: tuple[set[Frame], set[Frame]] = set(), set()
    for windows in data.values():
        for doc, _, left, right, _ in windows:
            if left and right:
                seen[doc % 2].add((left, right))
    candidates: dict[Frame, set[str]] = {k: set() for k in seen[0] & seen[1]}
    del seen
    for _, tokens in corpus():
        for i in range(1, len(tokens) - 1):
            key = tokens[i - 1], tokens[i + 1]
            if (occupants := candidates.get(key)) is not None:
                occupants.add(intern(tokens[i]))
                if len(occupants) > LIMIT:
                    del candidates[key]
    return set(candidates)


def align(windows: list[Window]) -> dict[str, Inventory]:
    """Separate signed origin patterns and preserve the article half."""
    rows: dict[str, Inventory] = {
        method: (set(), set())
        for method in ("Single", "Both", "SameSide", "Gap", "Four", "Mirror", "Rotate")
    }
    pairs: tuple[list[Frame], list[Frame]] = [], []
    for doc, far_left, left, right, far_right in windows:
        half = doc % 2
        if left:
            rows["Single"][half].add(("-", left))
        if right:
            rows["Single"][half].add(("+", right))
        if left and right:
            rows["Both"][half].add((left, right))
            rows["Mirror"][half].add((right, left) if half else (left, right))
            pairs[half].append((left, right))
        if far_left:
            rows["SameSide"][half].add(("-", far_left, left))
        if far_right:
            rows["SameSide"][half].add(("+", right, far_right))
        if far_left and right:
            rows["Gap"][half].add(("-", far_left, right))
        if left and far_right:
            rows["Gap"][half].add(("+", left, far_right))
        if far_left and far_right:
            rows["Four"][half].add((far_left, left, right, far_right))
    for half, slots in enumerate(pairs):
        for i, (left, _) in enumerate(slots):
            right = slots[(i + len(slots) // 2) % len(slots)][1]
            rows["Rotate"][half].add((left, right))
    return rows


def compare(
    a: dict[str, Inventory],
    b: dict[str, Inventory],
    small: set[Frame] | None,
    *,
    pooled: bool = True,
) -> Scores:
    """Share positions only across the two article halves."""
    results: Scores = {}
    for name, (a0, a1) in a.items():
        b0, b1 = b[name]
        x, y = a0 & b1, a1 & b0
        shared = len(x) + len(y)
        union = len(a0) + len(b1) + len(a1) + len(b0) - shared or 1
        results[name] = Fraction(shared, union)
        if name == "Both":
            if pooled:
                results["Pooled"] = overlap(a0 | a1, b0 | b1)
            if small is not None:
                count = sum(frame in small for part in (x, y) for frame in part)
                results["Narrow"] = Fraction(count, union)
                results["Wide"] = Fraction(shared - count, union)
    return results


def subset(doc: int, scale: int) -> bool:
    """Sample nested sets of articles independently of left/right comparison."""
    return doc // 2 % 100 < scale


def opposition() -> list[Probe]:
    """Read the separate contrasts with opposites."""
    path = Path(__file__).parents[1] / "opposition" / "replication.txt"
    return [
        ("replication", line.split())
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def ordinary_pairs(
    observed: list[list[Window]], small: set[Frame] | None, *, adjacent_only: bool
) -> Pairs:
    """Compare all six pairs before asking which pairing was intended."""
    rows = [align(o) for o in observed]
    if adjacent_only:
        rows = [
            {k: row[k] for k in ("Single", "Both", "Mirror", "Rotate")} for row in rows
        ]
    docs = [{r[0] for r in o} for o in observed]
    pairs: Pairs = {}
    for i, j in combinations(range(4), 2):
        scores = compare(rows[i], rows[j], small)
        scores["Article"] = overlap(docs[i], docs[j])
        pairs[(i, j)] = pairs[(j, i)] = scores
    return pairs


def immediate(uses: list[Window]) -> tuple[Counter[Frame], Counter[Frame]]:
    """Count individual origins and simultaneous pairs for the same uses."""
    columns: Counter[Frame] = Counter()
    frames: Counter[Frame] = Counter()
    for _, _, left, right, _ in uses:
        if left:
            columns[("-", left)] += 1
        if right:
            columns[("+", right)] += 1
        if left and right:
            frames[(left, right)] += 1
    return columns, frames


def equal_pairs(observed: list[list[Window]]) -> Pairs:
    """Give all four Masses the same number of uses for every comparison."""
    counts = [len(rows) for rows in observed]
    k = min(100, *counts)
    adjacent, joint = zip(*(immediate(uses) for uses in observed), strict=True)
    pairs: Pairs = {}
    for i, j in combinations(range(4), 2):
        n, m = counts[i], counts[j]
        scores = {"Size": Fraction(min(n, m), max(n, m) or 1)}
        for name, rows in (("Single", adjacent), ("Both", joint)):
            scores["Pooled" + name] = overlap(rows[i].keys(), rows[j].keys())
            scores["Equal" + name] = equal_overlap(rows[i], n, rows[j], m, k)
        pairs[(i, j)] = pairs[(j, i)] = scores
    return pairs


def strict_pairing(pairs: Pairs, method: str) -> int:
    """Return a pairing only if all four Masses strictly prefer their partners."""
    for pairing in (1, 2, 3):
        if all(
            pairs[(i, i ^ pairing)][method] > pairs[(i, i ^ rival)][method]
            for i in range(4)
            for rival in (1, 2, 3)
            if rival != pairing
        ):
            return pairing
    return 0


def directed(pairs: Pairs, *, complete: bool) -> Iterator[tuple[str, bool, int]]:
    """Compare each partner to each foil. Toggling bit 0 gives the partner."""
    for i in range(4):
        for foil in (i ^ 2, i ^ 3):
            for method, desired in pairs[(i, i ^ 1)].items():
                other = pairs[(i, foil)][method]
                outcome = (desired > other) - (desired < other) if complete else 0
                yield method, foil == i ^ 2, outcome


def show_strict(groups: list[str], strict: dict[str, dict[str, Counter[int]]]) -> None:
    """Omit the associated-foil subset because each quartet has one pairing."""
    print("Strict pairings, intended / crossed / other / abstained")
    fields = [g for g in groups if g != "associated"]
    print("Method", *fields, sep="\t")
    for name, counts in strict.items():
        print(
            name,
            *("/".join(str(counts[g][i]) for i in (1, 2, 3, 0)) for g in fields),
            sep="\t",
            flush=True,
        )


def report(
    tests: list[Probe],
    read: Callable[[str], list[Window]],
    small: set[Frame] | None,
    *,
    adjacent_only: bool = False,
    equal: bool = False,
) -> None:
    """Score whole quartets, including all ties and missing words."""
    groups = ["all", "kind", "near", "linked", "associated", "opposite"]
    if any(group == "replication" for group, _ in tests):
        groups.append("replication")
    totals: dict[str, dict[str, Counter[int]]] = defaultdict(
        lambda: {k: Counter() for k in groups}
    )
    strict: dict[str, dict[str, Counter[int]]] = defaultdict(
        lambda: {k: Counter() for k in groups}
    )
    missing: Counter[str] = Counter()
    for group, words in tests:
        observed = [read(w) for w in words]
        if not all(observed):
            missing[group] += 1
        if equal:
            pairs = equal_pairs(observed)
            for method in pairs[(0, 1)]:
                choice = strict_pairing(pairs, method) if all(observed) else 0
                strict[method][group][choice] += 1
                if group != "replication":
                    strict[method]["all"][choice] += 1
        else:
            pairs = ordinary_pairs(observed, small, adjacent_only=adjacent_only)
        for method, linked, outcome in directed(pairs, complete=all(observed)):
            if group != "replication":
                totals[method]["all"][outcome] += 1
            totals[method][group][outcome] += 1
            if group == "linked" and linked:
                totals[method]["associated"][outcome] += 1
    print("Missing quartets", missing)
    print("Method", *groups, sep="\t")
    for name, counts in totals.items():
        print(name, *(summary(counts[group]) for group in groups), sep="\t", flush=True)
    if equal:
        show_strict(groups, strict)


def inspect(
    words: list[str], data: dict[str, list[Window]], small: set[Frame] | None
) -> None:
    """Show two alternatives and the actual holes supporting the comparison."""
    print("Occurrences", {w: len(data[w]) for w in words})
    if not all(data.values()):
        print("No comparison. Unseen Masses", [w for w in words if not data[w]])
        return
    ref, *others = words
    k = min(100, *map(len, data.values()))
    frames = {
        w: Counter((left, right) for _, _, left, right, _ in rows if left and right)
        for w, rows in data.items()
    }
    a = align(data[ref])
    for word in others:
        b = align(data[word])
        both = (a["Both"][0] & b["Both"][1]) | (a["Both"][1] & b["Both"][0])
        print(ref, word, "distinct frames shared", len(both))
        if small is not None:
            narrow_pairs = sorted(k for k in both if k in small)
            print("Narrow", len(narrow_pairs), "first ten", narrow_pairs[:10])
        print({name: str(v) for name, v in compare(a, b, small).items()})
        pooled = equal_overlap(
            frames[ref], len(data[ref]), frames[word], len(data[word]), k
        )
        print(f"Pooled over equal samples of {k} uses: {float(pooled):.4%}")


def main() -> None:
    """Compare article membership to corresponding holes in other articles."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compare", nargs=3, action="append", metavar=("A", "B", "C"))
    parser.add_argument(
        "--equal",
        action="store_true",
        help="Compare equal numbers of uses per quartet.",
    )
    parser.add_argument(
        "--pg19",
        action="store_true",
        help="Use PG-19 for named comparisons. Omit width calculations.",
    )
    parser.add_argument(
        "--deduplicate",
        action="store_true",
        help="Keep the first occurrence of each case-folded training paragraph.",
    )
    parser.add_argument(
        "--exact-centers",
        action="store_true",
        help="In --compare require exact case at the center, still folding both origins.",
    )
    args = parser.parse_args()
    if args.equal and args.compare:
        parser.error("Named comparisons already include equal-use scores")
    if (args.exact_centers or args.pg19) and not args.compare:
        parser.error("--exact-centers and --pg19 apply to named --compare questions")
    if args.compare:
        questions: list[list[str]] = args.compare
        if not args.exact_centers:
            questions = [[w.casefold() for w in q] for q in questions]
        wanted = {w for q in questions for w in q}
        examples, _ = collect(
            wanted,
            deduplicate=args.deduplicate,
            exact=args.exact_centers,
            pg19=args.pg19,
        )
        widths = None if args.pg19 else narrow(examples)
        for question in questions:
            inspect(question, {w: examples[w] for w in question}, widths)
        return
    tests = probes()
    replication = opposition()
    balanced = probes("replication.txt")
    data, sizes = collect(
        {w for _, words in tests + replication + balanced for w in words},
        deduplicate=args.deduplicate,
    )
    for scale in (1, 10, 100):
        sizes_here = [size for doc, size in sizes.items() if subset(doc, scale)]
        print(
            scale,
            "percent",
            len(sizes_here),
            "articles",
            sum(sizes_here),
            "tokens",
            flush=True,
        )

        def selected(word: str, share: int = scale) -> list[Window]:
            return [r for r in data[word] if subset(r[0], share)]

        if scale == 100:
            small = None if args.equal else narrow(data)
            report(tests + replication, selected, small, equal=args.equal)
            print("Balanced replication")
            report(balanced, selected, small, equal=args.equal)
        else:
            report(tests, selected, None, equal=args.equal)


if __name__ == "__main__":
    main()
