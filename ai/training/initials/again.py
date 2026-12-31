"""Look for a proposed spelling later in an article after writing has finished."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import Articles
from ai.training.initials.novel import labels
from ai.training.initials.scan import END, MARK
from ai.training.initials.score import records

if TYPE_CHECKING:
    from ai.training.initials.scan import Example
    from ai.training.initials.score import Row


class Uses(NamedTuple):
    """Keep earlier positions separate from later ordinary occurrences."""

    before: set[str]
    after: set[str]
    elsewhere: set[str]


def uses(lines: list[list[str]], offset: int, e: Example) -> Uses:
    """Exclude the two positions to be written and subsequent parenthetic labels."""
    origin = e.row - offset
    if (
        lines[origin][e.column] != MARK
        or tuple(lines[origin][e.column + 1 : e.column + 7]) != e.later
    ):
        raise ValueError("The input does not match this article")
    start = set(lines[origin][: e.column])
    for line in lines[:origin]:
        start.update(line)
    same = set()
    other = set()
    for i, line in enumerate(lines[origin:]):
        begin = 0 if i else e.column + 3
        for j in range(begin, len(line)):
            if (
                j > 0
                and j + 1 < len(line)
                and line[j - 1] == MARK
                and line[j + 1] == END
            ):
                continue
            (other if i else same).add(line[j])
    return Uses(start, same | other, other)


def alternatives(row: Row) -> dict[str, str]:
    """Compare spellings at the very same openings with no extra selection."""
    names = ("revised", "simple", "case", "skip", "few", "frequent", "backward")
    results = {name: row.outputs[name] for name in names}
    results["author"] = row.example.answer()
    return results


def run(split: str, *, show: bool) -> None:
    """Look at every decision by Prefer and every truly new author spelling."""
    corpus = Articles(split)
    _, folded = labels()
    pages: dict[str, set[str]] = defaultdict(set)
    counts: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    total: Counter[str] = Counter()
    for row in records(split):
        p = row.location
        e = row.example
        out = row.outputs
        groups = []
        if out["pair.#prefer"] == "1":
            groups.append("selected")
            if out["revised"] not in folded:
                groups.append("proposed")
        if "folded" in p.groups:
            groups.append("written")
        if not groups:
            continue
        page = corpus.by_row(e.row)
        history = uses(
            [line.split() for line in corpus.paragraphs(page)], page.first, e
        )
        answer = e.answer()
        for g in groups:
            pages[g].add(p.page)
            total[g] += 1
            for key, w in alternatives(row).items():
                tally = counts[(g, key)]
                if not w:
                    continue
                tally["available"] += 1
                tally["before"] += w in history.before
                tally["hit"] += w == answer
                tally["again"] += w in history.after
                tally["other"] += w in history.elsewhere
                tally["hit_again"] += w == answer and w in history.after
                tally["fresh"] += w not in history.before and w in history.after
                tally["new_again"] += w not in folded and w in history.after
            if (
                show
                and g == "proposed"
                and (out["revised"] in history.after or out["revised"] == answer)
            ):
                print(
                    p.page,
                    e.row,
                    e.column,
                    " ".join(e.prior),
                    MARK,
                    out["revised"],
                    "/",
                    " ".join(e.later[:2]),
                    out["revised"] in history.before,
                    out["revised"] in history.after,
                    out["revised"] in history.elsewhere,
                    sep="\t",
                )
    fields = (
        "available",
        "before",
        "hit",
        "again",
        "other",
        "hit_again",
        "fresh",
        "new_again",
    )
    print("set writer n pages", *fields)
    for (g, k), c in counts.items():
        print(g, k, total[g], len(pages[g]), *(c[f] for f in fields))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", choices=["dev", "test"], default="dev")
    parser.add_argument("--show", action="store_true")
    opts = parser.parse_args()
    run(opts.split, show=opts.show)
