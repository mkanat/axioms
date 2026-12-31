"""Look for six actual Masses, or the word after X, in the later paragraphs."""

from __future__ import annotations

import argparse
from collections import defaultdict
from fractions import Fraction
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import Articles
from ai.training.recurrence.reading.panel import SUPPLEMENT, WRITERS, N, majority, panel
from ai.training.recurrence.reading.ratings import ratings

if TYPE_CHECKING:
    from ai.training.recurrence.reading.panel import Item

type Words = tuple[str, ...]


def following(line: Words, x: Words) -> set[str]:
    """Keep every right neighbor, including positions from overlapping matches."""
    w = len(x)
    return {line[j + w] for j in range(len(line) - w) if line[j : j + w] == x}


class Evidence(NamedTuple):
    """Observe use beyond the introduction without changing a sealed reply."""

    item: Item
    later: set[str]
    fresh: set[str]
    content: int
    y: str
    before: set[str]
    lead: set[str]
    body: set[str]

    def new(self, *, whole: bool) -> bool:
        """Require an alphabetic word after X in a previously unobserved position."""
        return bool(self.y) and self.y not in (self.lead if whole else self.before)


def inspect(i: Item, v: list[str], pages: Articles) -> Evidence:
    """Keep positions inside paragraph boundaries."""
    page = pages.at(i.t.row)
    if page.page != i.page:
        raise ValueError("Incorrect article")
    head, *rest = pages.paragraphs(page)
    first = tuple(head.casefold().split())
    if first[: i.t.cut] != tuple(v[t] for t in i.t.visible):
        raise ValueError("Inconsistent article opening")
    x = first[: i.w]
    intro = " " + " ".join(first) + " "
    text = " " + " \n ".join(rest).casefold() + " "
    later = set()
    fresh = set()
    for k, z in i.proposals.items():
        if 0 in z:
            continue
        phrase = " " + " ".join(v[y] for y in z) + " "
        if phrase in text:
            later.add(k)
            if phrase not in intro:
                fresh.add(k)
    tokens = i.proposals["move"]
    after = i.h + i.w
    content = sum(v[t].isalpha() for t in tokens[: i.h] + tokens[after:])
    y = v[tokens[after]] if after < len(tokens) else ""
    body = set()
    for paragraph in rest:
        body.update(following(tuple(paragraph.casefold().split()), x))
    return Evidence(
        i,
        later,
        fresh,
        content,
        y if y.isalpha() else "",
        following(first[: i.t.cut], x),
        following(first, x),
        body,
    )


def comparison(
    rows: list[Evidence], *, whole: bool, joined: bool
) -> tuple[int, int, int, int, Fraction]:
    """Average over all other eligible donors at the same width and offset."""
    pool: dict[tuple[int, ...], list[Evidence]] = defaultdict(list)
    for r in rows:
        if r.new(whole=whole):
            i = r.item
            b = i.t.visible[i.w : i.w + 2] if joined else ()
            pool[(i.w, i.h, *b)].append(r)
    total = all_hits = n = hits = 0
    expected = Fraction()
    for cases in pool.values():
        for r in cases:
            total += 1
            actual = r.y in r.body
            all_hits += actual
            banned = r.lead if whole else r.before
            alternatives = [s.y for s in cases if s is not r and s.y not in banned]
            if alternatives:
                n += 1
                hits += actual
                expected += Fraction(
                    sum(y in r.body for y in alternatives), len(alternatives)
                )
    return total, all_hits, n, hits, expected


def summary(group: str, rows: list[Evidence]) -> None:
    """Count pages, actual hits and chance matches in equally sized positions."""
    print(group, len(rows))
    for k in WRITERS:
        print(
            k,
            sum(0 not in r.item.proposals[k] for r in rows),
            sum(k in r.later for r in rows),
            sum(k in r.fresh for r in rows),
        )
    print("move-extra-words", sum("move" in r.fresh and r.content >= 2 for r in rows))
    for whole in (False, True):
        for joined in (False, True):
            *counts, expected = comparison(rows, whole=whole, joined=joined)
            print(
                "intro" if whole else "prefix",
                "with-B" if joined else "plain",
                *counts,
                round(float(expected), 2),
            )


def run(split: str, article: str | None) -> None:
    """Compare every qualifying page and then the blind panels."""
    items, v = panel(split, every=True)
    pages = Articles(split)
    if article is not None:
        i = next(i for i in items if i.page == article)
        row = inspect(i, v, pages)
        phrase = " " + " ".join(v[x] for x in i.proposals["move"]) + " "
        extension = " " + " ".join([*(v[x] for x in i.t.visible[: i.w]), row.y]) + " "
        print(i.page, i.t.cut, phrase, extension)
        for j, para in enumerate(pages.paragraphs(pages.at(i.t.row))):
            p = " " + para.casefold() + " "
            if not j or phrase in p or (row.y and extension in p):
                print(j, para)
        return
    rows = [inspect(i, v, pages) for i in items]
    print("method six later absent-in-intro")
    print("scope alignment proposed observed compared observed-in-comparison expected")
    summary("all", rows)
    summary("clear", [r for r in rows if r.item.t.clear])
    n = N[split]
    selected = (
        rows[:n] + [r for r in rows[n:] if majority(r.item.t)][: SUPPLEMENT[split]]
    )
    fit = ratings([r.item for r in selected], v, split, "fit", collect=False)
    for group, part in (("sample", slice(n)), ("extra", slice(n, None))):
        for flag in (True, False):
            shown = [
                r
                for r, f in zip(selected[part], fit[part], strict=True)
                if f["move"].accepts() == flag
            ]
            if shown:
                aa = [r for r in shown if r.new(whole=True)]
                print(
                    group,
                    flag,
                    len(shown),
                    sum("move" in r.later for r in shown),
                    sum("move" in r.fresh for r in shown),
                    len(aa),
                    sum(r.y in r.body for r in aa),
                )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=N)
    parser.add_argument("page", nargs="?")
    args = parser.parse_args()
    run(args.split, args.page)
