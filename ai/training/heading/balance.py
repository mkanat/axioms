"""Check whether prolific pages and repeated short spellings dominate the counts."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from itertools import groupby
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.prepare import number
from ai.training.heading.feedback import linked, rare
from ai.training.heading.writer import Writer

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.heading.feedback import Answers, Rare
    from ai.training.heading.openings import Trial
    from ai.training.heading.predict import Proposals

type Case = tuple[Trial, Trial, Proposals, Answers]
type Scores = dict[str, int]


class Pair(NamedTuple):
    """Retain the exposed prefix and a stable per-place ordering for subsamples."""

    h: str
    j: str
    order: int
    clean: bool
    next_scores: Scores
    here_scores: Scores


def pair(w: Writer, names: Rare, example: Case) -> Pair:
    """Derive the proposed spellings and verify both sides against supplied labels."""
    t, u, g, p = example
    h = t.outcome.line
    j = u.outcome.line
    tests = {
        "via": w.heads[p["union"].via],
        "direct": w.heads[p["union"].direct],
        "before": w.heads[p["old"].via],
        "shown": g["linked"],
        "any": w.heads[names.get(h, (0, 0))[1]] or g["linked"],
    }
    order = number(f"heading-check/{t.page}/{t.cut}")
    return Pair(
        h,
        j,
        order,
        not (t.outcome.repeated_span or u.outcome.repeated_span),
        {m: int(x == j) for m, x in tests.items()} if j else {},
        {m: int(h == w.heads[p[m].here]) for m in ("union", "old", "rotated_union")},
    )


def groups(page: list[Pair], names: Rare) -> Iterator[tuple[str, Scores]]:
    """Compare all pairs to one observation per spelling or per page."""
    seen: set[tuple[str, str]] = set()
    earlier: set[str] = set()
    for i, row in enumerate(page):
        yield "headings", row.here_scores
        if i == 0:
            yield "first", row.here_scores
        if row.j:
            yield "all", row.next_scores
            yield "same" if row.h == row.j else "different", row.next_scores
            if (row.h, row.j) not in seen:
                yield "once", row.next_scores
            if row.h not in earlier:
                yield "first_here", row.next_scores
            if row.h in names:
                yield "rare", row.next_scores
                if row.clean:
                    yield "fresh_rare", row.next_scores
            if row.h[0].isalpha() and row.j[0].isalpha():
                yield "letters", row.next_scores
                if row.clean and row.j != row.h:
                    yield "fresh_distinct_letters", row.next_scores
            seen.add((row.h, row.j))
        earlier.add(row.h)
    if len(page) > 1:
        yield "random", min(page[:-1], key=lambda r: r.order).next_scores


def tally(split: str) -> None:
    """Let each article contribute the same weight to a mean and sign comparison."""
    w = Writer()
    names = rare(w, split)
    totals: dict[str, Counter[str]] = defaultdict(Counter)
    averages: dict[str, dict[str, float]] = defaultdict(lambda: defaultdict(float))
    delta: Counter[tuple[str, str]] = Counter()
    for _, lines in groupby(linked(w, split), key=lambda z: z[0].page):
        sheet = [pair(w, names, row) for row in lines]
        per_page: dict[str, Counter[str]] = defaultdict(Counter)
        for row in sheet[:-1]:
            r = row.next_scores
            delta[(row.h, row.j)] += r["via"] - r["direct"]
        for group, scores in groups(sheet, names):
            per_page[group].update(scores)
            per_page[group]["n"] += 1
        for group, data in per_page.items():
            total = totals[group]
            total.update(data)
            total["pages"] += 1
            for method, value in data.items():
                averages[group][method] += value / data["n"]
            if "via" in data:
                total["more"] += data["via"] > data["direct"]
                total["less"] += data["via"] < data["direct"]
                total["more_any"] += data["any"] > data["shown"]
                total["less_any"] += data["any"] < data["shown"]
    for key, summary in totals.items():
        print(key, dict(summary))
        n = summary["pages"]
        ratios = {m: round(s / n, 6) for m, s in averages[key].items() if m != "n"}
        print("page", key, ratios)
    print("favours inferred", delta.most_common(8))
    print("favours direct", (-delta).most_common(8))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    tally(parser.parse_args().split)
