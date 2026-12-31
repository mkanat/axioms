"""Exploratory controls and an alignment inside a single Mass."""

from __future__ import annotations

from collections import Counter
from itertools import groupby
from typing import TYPE_CHECKING

from ai.training.relations.transfer import Best, Table, cells, form, spans

if TYPE_CHECKING:
    from collections.abc import Iterator, Mapping

    from ai.training.relations.transfer import Examples, Row

type Cut = tuple[int, tuple[str, ...], tuple[str, ...]]


def ordinal(
    pages: Mapping[str, Row], examples: Examples, titles: list[str]
) -> dict[str, list[str]]:
    """Count from Start after retaining only spans of an observed form."""
    forms = {form(tuple(answer.split())) for _, answer in examples}

    def ordered(title: str) -> Iterator[str]:
        row = pages.get(title, ())
        for i, j in spans(row):
            if form(row[i:j]) in forms:
                yield " ".join(row[i:j])

    counts = Counter(
        k for title, y in examples for k, text in enumerate(ordered(title)) if text == y
    )
    results = {}
    for title in titles:
        best = Best()
        for k, value in enumerate(ordered(title)):
            best.add(value, counts[k])
        results[title] = sorted(best.answers)
    return results


def cut(word: str, n: int) -> tuple[str, str]:
    """Take n letters from Start for positive n, or from End for negative n."""
    if n > 0:
        return word[:n], word[n:]
    return word[n:], word[:n]


def inside(pages: Mapping[str, Row], examples: Examples) -> tuple[Table, set[Cut]]:
    """Also align on a wider Mass if the example occupies one end of it."""
    table = Table()
    cuts: set[Cut] = set()
    for title, answer in examples:
        row = pages.get(title, ())
        extra = []
        for i, word in enumerate(row):
            for n in (len(answer), -len(answer)):
                part, rest = cut(word, n)
                if rest and part == answer:
                    cuts.add((n, form(tuple(part)), form(tuple(rest))))
                    extra.append((i, i + 1))
        table.observe(row, answer, tuple(extra))
    return table, cuts


def runs(pattern: Row) -> Row:
    """Allow a run of the same character form to occupy a different width."""
    return tuple(key for key, _ in groupby(pattern))


def segments(word: str, cuts: set[Cut]) -> Iterator[tuple[str, bool]]:
    """Yield proposed answers and whether the rest matches at every position."""
    for n, expected, extra in cuts:
        part, rest = cut(word, n)
        if rest and form(tuple(part)) == expected:
            observed = form(tuple(rest))
            if runs(observed) == runs(extra):
                yield part, observed == extra


def checks(
    title: str, row: Row, table: Table, expanded: Table, cuts: set[Cut]
) -> dict[str, list[str]]:
    """Compare order under the same form filter and test the inner alignment."""
    results = {
        name: Best()
        for name in (
            "away",
            "form_bag",
            "form_unsigned",
            "form_reflected",
            "fixed",
            "inside",
            "inside_first",
        )
    }
    heading = set(title.casefold().split())
    for i, j in spans(row):
        local = cells(row, i, j)
        options = list(segments(row[i], cuts)) if j == i + 1 else []
        if form(row[i:j]) in table.forms:
            answer = " ".join(row[i:j])
            if not heading.intersection(answer.casefold().split()):
                results["away"].add(answer, len(row) - i)
            scores = table.compare(local)
            for method in ("bag", "unsigned", "reflected"):
                results["form_" + method].add(answer, scores[method])
            options.append((answer, True))
        for option, strict in options:
            support = sum(expanded.positions[cell] for cell in local)
            if strict:
                results["fixed"].add(option, support)
            results["inside"].add(option, support)
            results["inside_first"].add(option, len(row) - i)
    return {name: sorted(best.answers) for name, best in results.items()}
