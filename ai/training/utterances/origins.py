"""Resolve ties between aligned openings using positions from the changed Mass."""

from __future__ import annotations

import argparse
from array import array
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import Index
from ai.training.utterances.changes import load
from ai.training.utterances.matrix import WIDTH
from ai.training.utterances.measure import absent, predictions
from ai.training.utterances.observe import DATA, MAX_WORDS, OUT, simple
from ai.training.utterances.prose import prompts
from ai.training.utterances.run import Changes, Openings, spell
from ai.training.utterances.study import panel, predict

if TYPE_CHECKING:
    from collections.abc import Iterable

    from ai.training.utterances.observe import Words
    from ai.training.utterances.run import Source
    from ai.training.utterances.study import Trial

CHECKS = (
    "original",
    "short",
    "attested",
    "position",
    "unsigned",
    "reverse",
    "together",
    "common",
    "first",
    "lexical",
    "mark",
)
SAME = ("position", "unsigned", "together", "common")
METHODS = (*CHECKS, *("same " + label for label in SAME), "position copy")


class Columns:
    """Count each observed positive and negative offset from a visible word."""

    def __init__(self, origins: Iterable[int]) -> None:
        """Reserve absent cells for zero, accumulating any position in slot zero."""
        self.groups: dict[int, dict[int, array[int]]] = {w: {} for w in origins}
        self.zero: array[int] = array("I", [0]) * (2 * MAX_WORDS + 1)
        self.frequency: Counter[int] = Counter()

    def observe(self, terms: Words) -> None:
        """Update only needed rows of the position matrix."""
        self.frequency.update(terms)
        for i, origin in enumerate(terms):
            group = self.groups.get(origin)
            if group is None:
                continue
            for j, word in enumerate(terms):
                if i == j:
                    continue
                counts = group.get(word)
                if counts is None:
                    counts = self.zero[:]
                    group[word] = counts
                counts[j - i] += 1
                counts[0] += 1

    def fill(self, book: Index) -> None:
        """Use one copy of every simple 4-12 word row, including its mark."""
        for n in range(4, MAX_WORDS + 1):
            for _, terms in simple(book, n):
                self.observe(terms)
            print(
                n,
                sum(len(group) for group in self.groups.values()),
                "pairs",
                flush=True,
            )

    def scores(self, origin: int, distance: int, ending: Words) -> dict[str, int]:
        """Ask how often the least-supported position is actually occupied."""
        group = self.groups[origin]
        cells = [group.get(w, self.zero) for w in ending]
        positive = [c[d] for d, c in enumerate(cells, distance)]
        minimum = min(positive)
        return {
            "original": 0,
            "short": -len(ending),
            "attested": int(bool(minimum)),
            "position": minimum,
            "unsigned": min(c[d] + c[-d] for d, c in enumerate(cells, distance)),
            "reverse": min(
                positive[-1], *(c[-d] for d, c in enumerate(cells[:-1], distance))
            ),
            "together": min(c[0] for c in cells),
            "common": min(self.frequency[w] for w in ending),
            "first": positive[0],
            "lexical": min(positive[:-1]),
            "mark": positive[-1],
        }


class Query(NamedTuple):
    """Keep the strength of the winning opening and its current ending."""

    uid: int
    prefix: Words
    strength: int
    tied: int
    original: Words


def tests(split: str) -> list[Trial]:
    """Use the same four-word book or Tatoeba panels as before."""
    if split == "books":
        return prompts(WIDTH, Index(OUT / "normalized"))
    return panel(split, WIDTH)


def books() -> None:
    """Reconstruct the opening support and ties for the book transfer."""
    items = tests("books")
    book = Index(DATA / "index")
    replies = predict(book, [(q.uid, q.prompt) for q in items], WIDTH, OUT)
    with (
        (OUT / "books-4.tsv").open("w", encoding="utf-8") as out,
        (OUT / "prose-4.tsv").open(encoding="utf-8") as past,
    ):
        for i, (line, row) in enumerate(zip(past, replies, strict=True)):
            _, _, prompt, _, copy, projected, *_ = line.rstrip("\n").split("\t")
            if (prompt, copy, projected) != (row["prompt"], row["copy"], row["oneway"]):
                raise ValueError("Changed answers in transfer")
            if not i:
                print(*row, sep="\t", file=out)
            print(*row.values(), sep="\t", file=out)


def questions(book: Index, split: str) -> list[Query]:
    """Read the previous first choices, with all unobserved answers hidden."""
    items = []
    for r in predictions(OUT / f"{split}-4.tsv"):
        if r["row"] and int(r["ties"]) > 1:
            items.append(
                Query(
                    int(r["uid"]),
                    tuple(book.encode(r["prompt"].split())),
                    int(r["support"]),
                    int(r["ties"]),
                    tuple(book.encode(r["oneway"].split())),
                )
            )
    return items


def choose(
    q: Query, changes: Changes, matrix: Columns, sources: Iterable[Source]
) -> dict[str, tuple[int, Words]]:
    """Keep only candidates with the same strongest opening support."""
    ranks: dict[str, tuple[int, int]] = {}
    outputs = {}
    tied = 0
    for source in sources:
        if changes.strength[(source.old, source.new)] != q.strength:
            continue
        tied += 1
        terms = changes.changed_tail(source)
        scores = matrix.scores(source.new, len(q.prefix) - source.at, terms)
        if len(terms) == len(q.original) and terms[-1] == q.original[-1]:
            scores.update({"same " + label: scores[label] for label in SAME})
        for method, count in scores.items():
            score = count, -source.row
            if method not in ranks or score > ranks[method]:
                ranks[method] = score
                outputs[method] = source.row, terms
                if method == "position":
                    outputs["position copy"] = source.row, source.ending
    if tied != q.tied or outputs["original"][1] != q.original:
        raise ValueError("Original source or candidate set changed")
    return outputs


def generate(split: str) -> None:
    """Resolve each tie without access to desired length or continuation."""
    book = Index(DATA / "index")
    items = questions(book, split)
    matrix = Columns({w for q in items for w in q.prefix})
    matrix.fill(book)
    changes = Changes(load("after"), {}, {})
    lookup = Openings(book, [q.prefix for q in items], WIDTH)
    with (OUT / f"{split}-positions.tsv").open("w", encoding="utf-8") as out:
        print("uid", "position_row", *METHODS, sep="\t", file=out)
        for i, q in enumerate(items, 1):
            offers = choose(q, changes, matrix, lookup.rows(q.prefix))
            print(
                q.uid,
                offers["position"][0],
                *(spell(book, offers[k][1]) for k in METHODS),
                sep="\t",
                file=out,
            )
            if i % 10000 == 0:
                print(i, flush=True)


def report(split: str) -> None:
    """Score the saved alternatives, including abstentions and untied rows."""
    totals: dict[str, Counter[str]] = defaultdict(Counter)
    unseen = Index(OUT / "normalized")
    held = {int(r["uid"]): r for r in predictions(OUT / f"{split}-positions.tsv")}
    for q, r in zip(tests(split), predictions(OUT / f"{split}-4.tsv"), strict=True):
        if q.uid != int(r["uid"]) or bool(r["row"] and int(r["ties"]) > 1) != (
            q.uid in held
        ):
            raise ValueError("Missing or misplaced prediction")
        novel = absent(unseen, q.target)
        for name in METHODS:
            base = "copy" if name == "position copy" else "oneway"
            text = held[q.uid][name] if q.uid in held else r[base]
            c = totals[name]
            same = text == r["oneway"]
            c["different"] += not same
            c["exact"] += text == q.target
            c["gained"] += not same and text == q.target
            c["lost"] += not same and r["oneway"] == q.target
            c["first"] += text.split()[:1] == q.target.split()[:1]
            c["length"] += len(text.split()) == len(q.target.split())
            c["three+"] += text == q.target and len(text.split()) >= 4
            c["novel"] += text == q.target and novel
    for name, c in totals.items():
        print(name, dict(c))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test", "books"])
    parser.add_argument("--report", action="store_true")
    args = parser.parse_args()
    if not args.report:
        if args.split == "books":
            books()
        generate(args.split)
    report(args.split)
