"""Compare the three partitions of four held occurrences of a single spelling."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import islice
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.senses.scale import Stream, overlap
from ai.training.voynich.construct.conditional.corpus import SMALL, load, rows
from ai.training.voynich.construct.data import MAIN
from ai.training.voynich.construct.score import save

from .questions import questions

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.senses.scale import Profile
    from ai.training.voynich.construct.score import Values

    from .questions import Question

OUT = Path(__file__).with_name("results")
BOOKS = Path("tmp/symbols/pg19")
LIMIT = 1218
RULES = ("literal", "separate", "intersection", "joint", "base", "together", "reverse")
ORDERS = ((0,), (1,), (2,), (3,), (2, 1, 0), (3, 2, 1, 0), (4, 2, 1, 0))
type Evidence = tuple[Fraction, ...]
type Answer = tuple[int, ...]


def witnesses(a: Profile, b: Profile) -> Evidence:
    """Compare substitute sets, excluding the spelling being examined."""
    return (
        overlap(a.left, b.left) + overlap(a.right, b.right),
        overlap(a.left & a.right, b.left & b.right),
        overlap(a.joint, b.joint),
        overlap(a.reversed_joint, b.reversed_joint),
    )


def solve(q: Question, stream: Stream) -> list[Answer]:
    """Return the tied best partitions for each rule, with zero the observed partition."""
    profiles = [stream.profile(u.word, {-1: u.frame[0], 1: u.frame[1]}) for u in q.uses]

    def pair(i: int, j: int) -> Evidence:
        a, b = q.uses[i].frame, q.uses[j].frame
        return (
            Fraction(int(a[0] == b[0]) + int(a[1] == b[1])),
            *witnesses(profiles[i], profiles[j]),
        )

    scores = [
        tuple(x + y for x, y in zip(pair(0, i), pair(j, k), strict=True))
        for i, j, k in ((1, 2, 3), (2, 1, 3), (3, 1, 2))
    ]
    results = []
    for order in ORDERS:
        values = [tuple(score[i] for i in order) for score in scores]
        top = max(values)
        results.append(tuple(i for i, v in enumerate(values) if v == top))
    return results


def sixths(answer: Answer) -> int:
    """One, two and three winners divide six units exactly."""
    return 6 // len(answer) if 0 in answer else 0


def summarize(items: list[Question], stream: Stream) -> Iterator[Values]:
    """Count changes on the same comparisons. Keep spelling totals separate."""
    totals: dict[tuple[str, str, str], Counter[str]] = defaultdict(Counter)
    per_word: dict[tuple[str, str, str], Counter[str]] = defaultdict(Counter)
    for q in items:
        winners = solve(q, stream)
        previous = winners[RULES.index("base")]
        for subset in ("all", "apart") if q.apart else ("all",):
            for name, answer in zip(RULES, winners, strict=True):
                key = q.fold, subset, name
                word = q.uses[0].word
                c = totals[key]
                c["n"] += 1
                c["score"] += sixths(answer)
                c["unique"] += int(len(answer) == 1)
                c["unique_right"] += int(answer == (0,))
                c["changed"] += int(answer != previous)
                c["gain"] += int(sixths(answer) > sixths(previous))
                c["loss"] += int(sixths(answer) < sixths(previous))
                c["won"] += int(answer == (0,) and 0 not in previous)
                c["lost"] += int(previous == (0,) and 0 not in answer)
                per_word[key][word] += sixths(answer)
    for key, c in sorted(totals.items()):
        denom = Counter(
            q.uses[0].word
            for q in items
            if q.fold == key[0] and (key[1] == "all" or q.apart)
        )
        macro = sum(per_word[key][w] / (6 * n) for w, n in denom.items())
        changed = sum(
            per_word[key][w] != per_word[(key[0], key[1], "base")][w] for w in denom
        )
        yield (
            *key,
            *(
                c[k]
                for k in (
                    "n",
                    "score",
                    "unique",
                    "unique_right",
                    "changed",
                    "gain",
                    "loss",
                    "won",
                    "lost",
                )
            ),
            len(denom),
            f"{macro:.9f}",
            changed,
        )


def learn_books(
    stream: Stream, exclude: set[tuple[str, ...]], batch: int = 0
) -> tuple[int, int, int]:
    """Use consecutive complete books, preserving supplied token boundaries."""
    with (BOOKS / "books.tsv").open() as f:
        counts = [
            int(line.split("\t")[2])
            for line in islice(
                (r for r in f if r.startswith("train\t")), LIMIT * (batch + 1)
            )
        ]
    if len(counts) != LIMIT * (batch + 1):
        raise ValueError("Missing book data")
    used = words = omitted = 0
    with (BOOKS / "train.txt").open() as f:
        for line in islice(f, sum(counts[:-LIMIT]), sum(counts)):
            row = tuple(w.casefold() for w in line.split() if w.isalpha())
            if row in exclude:
                omitted += 1
                continue
            stream.observe([w.encode() for w in row])
            used += 1
            words += len(row)
    if used + omitted != sum(counts[-LIMIT:]):
        raise ValueError("Short book data")
    return used, words, omitted


def main() -> None:
    """Train only on token rows. Match all comparisons on the same held questions."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--books", action="store_true")
    args = parser.parse_args()
    tests = questions()
    output: list[Values] = []
    sizes: list[Values] = []
    if args.books:
        excluded = {
            row for p in MAIN for row in rows(load("large", p)[1]) if len(row) >= 5
        }
        stream = Stream({u.frame for q in tests for u in q.uses})
        sizes.append(("books", "all", *learn_books(stream, excluded)))
        output.extend(("books", *r) for r in summarize(tests, stream))
    else:
        for fold in MAIN:
            held = {row for row in rows(load("large", fold)[1]) if len(row) >= 5}
            items = [q for q in tests if q.fold == fold]
            for source in (*SMALL, "large"):
                stream = Stream({u.frame for q in items for u in q.uses})
                train = rows(load(source, fold)[0])
                usable = [r for r in train if r not in held]
                sizes.append(
                    (
                        source,
                        fold,
                        len(usable),
                        sum(map(len, usable)),
                        len(train) - len(usable),
                    )
                )
                for row in usable:
                    stream.observe([w.encode() for w in row])
                output.extend((source, *r) for r in summarize(items, stream))
    name = "books" if args.books else "brown"
    save(
        OUT / f"{name}.tsv",
        "source fold subset rule n sixths unique right changed gain loss won lost spellings macro_sum moved_spellings",
        output,
    )
    save(OUT / f"{name}-sizes.tsv", "source fold rows words omitted", sizes)


if __name__ == "__main__":
    main()
