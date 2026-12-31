"""Check the same draws with paragraph counts and a stricter novelty test."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from itertools import chain, pairwise
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.prepare import ROOT
from ai.training.seeded.run import (
    TRAIN_LIMIT,
    cases,
    direct,
    indirect,
    load,
    paired,
    rows,
    score,
    sign,
)

if TYPE_CHECKING:
    from collections.abc import Iterable

    from ai.training.seeded.run import Case, Pair, Table


class Study(NamedTuple):
    """Fixed decisions before inspecting the rest of the training corpus."""

    name: str
    questions: list[Case]
    decisions: Table


def study(corpus: str, split: str, *, frequent: bool) -> list[Study]:
    """Compare both ways of using a supplied origin on the very same questions."""
    train = load(corpus, frequent=frequent)
    first, second = cases(train, rows(corpus, split))
    literal = indirect(train, train.literal, train.literal)
    if frequent:
        return [Study("Frequent", second, {"Mass": score(second, literal)})]
    matchings = train.choices()
    supplied = {
        "Direct": score(first, direct(train, matchings["Meaning"])),
        "Mass": score(first, literal),
    }
    outside = {"Mass": score(second, literal)}
    for name, codes in matchings.items():
        moved = paired(train.literal, codes)
        either = {w: row | moved[w] for w, row in train.literal.items()}
        linked = indirect(train, either, either)
        supplied[name] = score(first, linked)
        if name == "Meaning":
            outside[name] = score(second, linked)
    return [Study("Supplied", first, supplied), Study("Outside", second, outside)]


def placements(h: Case) -> tuple[Pair, Pair, Pair, Pair]:
    """Collect evidence for all four possible placements symmetrically."""
    return (h.p, h.x), (h.q, h.y), (h.p, h.y), (h.q, h.x)


def observe(
    questions: Iterable[Case],
    text: Iterable[str],
    *,
    full: bool,
    limit: int = TRAIN_LIMIT,
) -> tuple[Counter[Pair], set[Pair]]:
    """Count shared paragraphs at the original scale, plus optional later sightings."""
    needed: dict[str, set[str]] = defaultdict(set)
    for h in questions:
        for p, x in placements(h):
            needed[p].add(x)
    together: Counter[Pair] = Counter()
    later: set[Pair] = set()
    total = 0
    milestone = 500_000_000
    for line in text:
        words = line.casefold().split()
        if total < limit:
            present = set(words)
            for p in needed.keys() & present:
                for x in needed[p] & present:
                    together[(p, x)] += 1
        for p, x in pairwise(words):
            if p in needed and x in needed[p]:
                if total < limit:
                    raise ValueError("Placement already seen in the original sample")
                later.add((p, x))
        total += len(words)
        if total >= limit and not full:
            break
        if total >= milestone:
            print(total, "tokens inspected so far", flush=True)
            milestone += 500_000_000
    print(total, "tokens inspected")
    return together, later


def inspect(
    panel: Study,
    together: Counter[Pair],
    later: set[Pair],
    *,
    full: bool,
    trace: bool = False,
) -> None:
    """Keep original scores on the strict subsets, including all ties."""
    totals: list[int] = []
    products: list[int] = []
    separate: list[int] = []
    absent: list[int] = []
    if trace:
        print("group\tdoc\tp\tx\tq\ty\tpx\tqy\tpy\tqx\tstill new\tMass")
    for i, h in enumerate(panel.questions):
        options = placements(h)
        a, b, c, d = (together[pair] for pair in options)
        totals.append(sign(a + b - c - d))
        products.append(sign((1 + a) * (1 + b) - (1 + c) * (1 + d)))
        if a + b + c + d == 0:
            separate.append(i)
        new = full and later.isdisjoint(options)
        if new:
            absent.append(i)
        if trace:
            print(
                panel.name,
                *h,
                a,
                b,
                c,
                d,
                int(new) if full else ".",
                panel.decisions["Mass"][i],
                sep="\t",
            )
    scores = panel.decisions | {"Sum": totals, "Product": products}

    def show(label: str, indices: list[int]) -> None:
        print(panel.name, label, len(indices))
        if indices:
            for rule, values in scores.items():
                counts = Counter(values[i] for i in indices)
                print(
                    rule,
                    counts[1],
                    counts[-1],
                    counts[0],
                    f"{(counts[1] + counts[0] / 2) / len(indices):.2%}",
                )
            docs = Counter(panel.questions[i].doc for i in indices)
            equal = sum(
                scores["Mass"][i] / docs[panel.questions[i].doc] for i in indices
            )
            print(
                "Documents",
                len(docs),
                "largest",
                *docs.most_common(1)[0],
                "Mass, equal documents",
                f"{(1 + equal / len(docs)) / 2:.2%}",
            )

    show("All", list(range(len(panel.questions))))
    show("No common paragraph", separate)
    if full:
        show("No adjacency in full training", absent)
        show("Both restrictions", sorted(set(absent).intersection(separate)))


def main() -> None:
    """Use the first probe list and the independent frequent-word inventory."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", choices=["pg19", "wiki"])
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("--trace", action="store_true")
    parser.add_argument(
        "--full", action="store_true", help="Scan all later PG-19 rows."
    )
    args = parser.parse_args()
    if args.corpus != "pg19" and args.full:
        parser.error("The main WikiText test already uses all training rows.")
    panels = study(args.corpus, args.split, frequent=False)
    panels.extend(study(args.corpus, args.split, frequent=True))
    questions = chain.from_iterable(panel.questions for panel in panels)
    with (ROOT / args.corpus / "train.txt").open(encoding="utf-8") as text:
        together, later = observe(questions, text, full=args.full)
    for panel in panels:
        inspect(panel, together, later, full=args.full, trace=args.trace)


if __name__ == "__main__":
    main()
