"""Write endings in earlier decision scenarios using the distinctive positions rule."""

from __future__ import annotations

import argparse
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT, Index
from ai.training.parallel.align import winners
from ai.training.parallel.revision.blocks import examples, project, rank
from ai.training.parallel.revision.confirm.check import Book, compare
from ai.training.parallel.revision.later.run import scenarios
from ai.training.parallel.revision.panel import HERE, Trial, read
from ai.training.parallel.revision.regroup import report
from ai.training.parallel.revision.signals import locate

if TYPE_CHECKING:
    from ai.training.parallel.align import Row
    from ai.training.parallel.revision.later.controls import Events
    from ai.training.parallel.revision.panel import Case

RULES = ("whole", "distinct", "immediate_pooled", "immediate_signed", "all", "distance")


def counts(a: Events, b: Events, c: Events) -> str:
    """Show the numerator and denominator before combining different cells."""
    only = a.keys() - b.keys()
    return f"{len(only.intersection(c))}/{len(only)}"


def complete(
    text: str, book: Book, *, trace: bool = False
) -> tuple[dict[str, list[Row]], list[Row]]:
    """Tie-break two templates by positions under the newly identified Mass."""
    options = examples(text)
    ranks = [rank(e)["whole"] for e in options]
    top = [e for e, u in zip(options, ranks, strict=True) if u == max(ranks)]
    possible = [project(e, separate=False) for e in top]
    results = dict.fromkeys(RULES, winners(possible))
    if trace:
        for item in possible:
            print("Offer", " ".join(item))
    if len(top) == 2:
        votes: Counter[str] = Counter()
        for s in locate(*top):
            a, b, c = (book.table(w) for w in s)
            margins = compare(a, b, c)
            if trace:
                print(s, counts(a, b, c), counts(b, a, c))
            for key in RULES[1:]:
                delta = margins[key]
                votes[key] += (delta > 0) - (delta < 0)
        for k, v in votes.items():
            if v:
                results[k] = [possible[0 if v > 0 else 1]]
    return results, possible


def evaluate(q: Case, book: Book, *, trace: bool) -> Trial:
    """Look up the answer only after writing the report."""
    if trace:
        print(q.name)
    endings, candidates = complete(q.text, book, trace=trace)
    if trace:
        print("Wrote", endings["distinct"], "expected", q.answer)
    return Trial(endings, q.answer, q.answer in candidates)


def main() -> None:
    """Use PG-19 or Tatoeba directly on a prefix or on the old panels."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prompt")
    parser.add_argument("--trace", action="store_true")
    parser.add_argument("--corpus", choices=("pg19", "tatoeba"), default="pg19")
    args = parser.parse_args()
    book = Book(Index(ROOT / args.corpus / "index"))
    if args.prompt:
        outputs, _ = complete(args.prompt, book, trace=args.trace)
        for answer in outputs["distinct"]:
            print(" ".join(answer))
        return
    cases = {
        "repeated": [q.pair(new=False) for q in scenarios()],
        "changed": [q.pair(new=True) for q in scenarios()],
        "wording": [
            pair
            for variant in ("a", "b")
            for pair in read(HERE / f"wording_{variant}.tsv")
        ],
    }
    for name, pairs in cases.items():
        data = [
            (evaluate(a, book, trace=args.trace), evaluate(b, book, trace=args.trace))
            for a, b in pairs
        ]
        report(name, data)


if __name__ == "__main__":
    main()
