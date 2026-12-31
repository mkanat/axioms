"""Independently replay both-mark evidence from raw training lines and page edges."""

from __future__ import annotations

import argparse
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.alternates.common import ARTICLES, DATA
from ai.training.alternates.discovery import distinct
from ai.training.alternates.layout.observe import FOLDER, select
from ai.training.alternates.layout.score import initial_match
from ai.training.alternates.nominate import Winner
from ai.training.alternates.terms import registry, strict
from ai.training.corpus.articles.lookup import Articles

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.alternates.terms import Term


def observed(
    line: bytes, opening: bytes, closing: bytes, forms: dict[bytes, int]
) -> Iterator[tuple[list[int], int]]:
    """Recover complete printed expressions on both sides of the learned mark."""
    start = line.find(opening)
    if start < 0:
        return
    text = line[:-1] + b" "
    while start >= 0:
        inside = start + len(opening)
        stop = text.find(closing, inside)
        if (
            stop >= 0
            and text.count(b" ", inside, stop) < 3
            and (y := forms.get(text[inside:stop])) is not None
        ):
            left = []
            boundary = start
            for _ in range(3):
                boundary = text.rfind(b" ", 0, boundary)
                x = forms.get(text[boundary + 1 : start])
                if x is not None:
                    left.append(x)
                if boundary < 0:
                    break
            if left:
                yield left, y
        start = text.find(opening, start + 1)


def count(forms: list[Term]) -> tuple[Counter[int], dict[int, int]]:
    """Recount distinct training pages per ordered pair, preserving its first page."""
    layout = select()
    if layout.first != 0 or layout.gap != 1:
        raise ValueError("This independent replay expects the observed forward layout")
    with (DATA / "words").open("rb") as f:
        names = {
            i: w.rstrip(b"\n")
            for i, w in enumerate(f)
            if i in {layout.before, layout.after}
        }
    opening = b" " + names[layout.before] + b" "
    closing = b" " + names[layout.after] + b" "
    lookup = {term.text.encode(): i for i, term in enumerate(forms)}
    initials = {
        i: lookup.get("".join(w[0] for w in term.text.split()).encode())
        for i, term in enumerate(forms)
        if " " in term.text
    }
    articles = Articles("train")
    totals: Counter[int] = Counter()
    equality: Counter[int] = Counter()
    first: dict[int, int] = {}
    seen: set[int] = set()
    used: set[int] = set()
    page = 0
    with (ARTICLES / "train.txt").open("rb") as f:
        for row, line in enumerate(f):
            if opening not in line:
                continue
            if row >= articles.rows[page + 1]:
                totals.update(seen)
                equality.update(used)
                seen.clear()
                used.clear()
                while row >= articles.rows[page + 1]:
                    page += 1
            for left, y in observed(line, opening, closing, lookup):
                k = left[-1] * len(forms) + y
                first.setdefault(k, page)
                seen.add(k)
                used.update(u for u in left if initials.get(u) == y)
    totals.update(seen)
    equality.update(used)
    print(
        len(equality),
        "equalities",
        equality.total(),
        "equality pages",
        len(totals),
        "ordered pairs",
        totals.total(),
        "pair pages",
        flush=True,
    )
    if len(equality) != layout.equalities or equality.total() != layout.pages:
        raise ValueError("Initial-collection replay failed")
    return totals, first


def update(table: dict[int, Winner], x: int, y: int, n: int) -> None:
    """Keep the highest distinct page support and every tie."""
    current = table.get(x)
    if current is None or current.score < n:
        table[x] = Winner(y, n, 1)
    elif current.score == n:
        table[x] = Winner(-1, n, current.ties + 1)


def replay() -> None:
    """Check all strict searches in both directions and locate order reversals."""
    forms = registry()
    totals, first = count(forms)
    answers: tuple[dict[int, Winner], dict[int, Winner]] = ({}, {})
    for key, n in totals.items():
        x, y = divmod(key, len(forms))
        if not distinct(forms[x], forms[y]) or not strict(forms[x], forms[y]):
            continue
        if initial_match(forms[x], forms[y]) or initial_match(forms[y], forms[x]):
            continue
        update(answers[0], x, y, n)
        update(answers[1], y, x, n)
    with (
        (FOLDER / "predictions").open(encoding="ascii") as f,
        (FOLDER / "opposite").open("w", encoding="ascii") as out,
    ):
        for line in f:
            x, level, method, role, y, n, ties = map(int, line.split())
            if level != 1 or method != 0:
                continue
            if answers[role].pop(x) != Winner(y, n, ties):
                raise ValueError("Strict nomination disagrees")
            if y < 0:
                continue
            a, b = x * len(forms) + y, y * len(forms) + x
            if role:
                a, b = b, a
            print(role, x, y, n, totals[b], first[a], first.get(b, -1), file=out)
    if any(answers):
        raise ValueError("Incomplete comparison")
    print("All strict searches checked in both directions")


if __name__ == "__main__":
    argparse.ArgumentParser(description=__doc__).parse_args()
    replay()
