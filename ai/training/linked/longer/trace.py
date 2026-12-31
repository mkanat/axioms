"""Show one open completion and the English rows supporting its wide exchange."""

from __future__ import annotations

import argparse
from collections import defaultdict
from fractions import Fraction
from typing import TYPE_CHECKING, cast

from ai.training.corpus.encyclopedia import tokenize
from ai.training.corpus.tatoeba import DEST
from ai.training.linked.continuation.movement import difference
from ai.training.linked.continuation.panel import Prompt
from ai.training.linked.continuation.run import Catalog
from ai.training.linked.longer.book import Book
from ai.training.linked.longer.collect import CAP, MAX_WIDTH, MIN_REST
from ai.training.linked.longer.study import propose
from ai.training.rephrase.exchanges import sentences

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.linked.longer.study import Witness
    from ai.training.linked.questions import Words


type Frame = tuple[int, tuple[str, ...]]


def examples(x: Words, y: Words) -> dict[Frame, tuple[int, int]]:
    """Find pairs of distinct rows whose only difference is this exact exchange."""
    found: dict[Words, dict[Frame, int]] = {x: {}, y: {}}
    initials = {x[0], y[0]}
    for i, row in enumerate(sentences()):
        if x[0] not in row and y[0] not in row:
            continue
        for start, w in enumerate(row):
            if w not in initials:
                continue
            form = x if w == x[0] else y
            stop = start + len(form)
            if row[start:stop] != form:
                continue
            rest = row[:start] + row[stop:]
            if sum(s[0].isalpha() for s in rest) >= MIN_REST:
                found[form].setdefault((start, rest), i)
    return {k: (found[x][k], found[y][k]) for k in found[x].keys() & found[y].keys()}


def supported(x: Words, y: Words) -> list[tuple[int, int]]:
    """Discard ambiguous frames according to the full inventory's size limit."""
    pairs = examples(x, y)
    widths: dict[int, set[tuple[int, int]]] = defaultdict(set)
    fills: dict[Frame, set[Words]] = defaultdict(set)
    for start, rest in pairs:
        for length in range(1, MAX_WIDTH + 1):
            widths[len(rest) + length].add((start, start + length))
    for row in sentences():
        for i, j in widths.get(len(row), ()):
            key = (i, row[:i] + row[j:])
            if (
                key in pairs
                and len(fills[key]) <= CAP
                and all(w[0].isalpha() for w in row[i:j])
            ):
                fills[key].add(row[i:j])
    return sorted(ids for k, ids in pairs.items() if len(fills[k]) <= CAP)


def references(positions: set[int]) -> Iterator[tuple[int, str]]:
    """Keep the actual Tatoeba ID and owner with each displayed row."""
    with (
        (DEST / "train.ids").open(encoding="utf-8") as ids,
        (DEST / "train.owners").open(encoding="utf-8") as owners,
    ):
        for i, (uid, owner, row) in enumerate(
            zip(ids, owners, sentences(), strict=True)
        ):
            if i in positions:
                yield (
                    i,
                    f"https://tatoeba.org/en/sentences/show/{uid.strip()} {owner.strip()} {' '.join(row)}",
                )


def verify(book: Book, i: int, j: int, count: int, number: int) -> None:
    """Look up two exchanged forms and optionally verify all their shared frames."""
    x, y = book.forms[i], book.forms[j]
    print(*x, "→", *y)
    print(
        "Shared frames",
        count,
        "uses",
        book.counts[i],
        book.counts[j],
        "coverage",
        Fraction(count, book.counts[i] + book.counts[j] - count),
    )
    if number > 0:
        pairs = supported(x, y)
        if len(pairs) != count:
            raise ValueError("Frame counts changed")
        print("Tatoeba CC BY 2.0 FR, tokenized and case folded")
        sources = dict(references({i for pair in pairs[:number] for i in pair}))
        for a, b in pairs[:number]:
            print(sources[a])
            print(sources[b])


def show(book: Book, t: Prompt, extra: Words, number: int, *, via: bool) -> None:
    """Explain the best change or a two-step proposal without direct evidence."""
    if via and extra:
        raise ValueError("Stop after the first difference for the two-step trial")
    result = propose(book, Catalog(), t, extra)
    endings = cast("dict[str, Words]", result["endings"])
    chosen = cast("dict[str, Witness]", result["applied"])
    methods = ["base", "short", "wide"]
    if via:
        methods.append("common_new")
    for name in methods:
        print(name, *t.prefix, *extra, "|", *endings[name])
    method = methods[-1]
    if method not in chosen:
        print("No exchange selected for this method.")
        return
    step = chosen[method]
    if step.via is None:
        verify(book, step.x, step.y, step.count, number)
        return
    for i, j in ((step.x, step.via), (step.via, step.y)):
        (count,) = (k.count for k in book.all[i] if k.key == j)
        verify(book, i, j, count, number)
    if number:
        raw = examples(book.forms[step.x], book.forms[step.y])
        print(
            "Other frames joining the two outside forms, without the ambiguity limit",
            len(raw),
        )


def query(source: str, prefix: str) -> tuple[Prompt, Words]:
    """Allow a clue ending at or beyond the first difference."""
    a = tuple(tokenize(source).casefold().split())
    p = tuple(tokenize(prefix).casefold().split())
    cut = difference(a, p) + 1
    if cut > min(len(a), len(p)):
        raise ValueError("Please give an actual change within the supplied words")
    return Prompt(a, p[:cut]), p[cut:]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source")
    parser.add_argument("prefix")
    parser.add_argument("--witnesses", type=int, default=0)
    parser.add_argument("--via", action="store_true")
    args = parser.parse_args()
    initial, more = query(args.source, args.prefix)
    show(Book([initial]), initial, more, args.witnesses, via=args.via)
