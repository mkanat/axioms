"""Explore where the readers' and writers' choices of initial word differ."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.corpus.articles.lookup import Articles
from ai.training.initials.reading.alone.compare import collect, compare
from ai.training.initials.reading.context import nearby
from ai.training.initials.reading.packet import METHODS, distinct
from ai.training.initials.reading.rate import read

if TYPE_CHECKING:
    from ai.training.initials.reading.alone.compare import Match
    from ai.training.initials.reading.rate import Judgments


def relation(begin: int, other: int) -> str:
    """Both intervals end at the last word. Describe the first one's length."""
    if not other:
        return "unknown"
    if begin == other:
        return "equal"
    return "shorter" if begin > other else "longer"


def readers(rows: list[Match]) -> None:
    """Compare with the positions chosen without seeing an abbreviation."""
    tallies: dict[str, Counter[str]] = defaultdict(Counter)
    for row in rows:
        c = row.case
        ref = row.reference()
        guess = row.guesses["prefer"]
        label = relation(guess.start, ref.start)
        t = tallies[label]
        t["n"] += 1
        t["shown"] += row.shown.start() == guess.start
        t["accepted"] += row.shown.accepted()
        t["spelling"] += compare(guess, ref)[1]
        t["exact"] += c.choices["prefer"] == c.choices["author"]
    fields = ("n", "shown", "accepted", "spelling", "exact")
    print("prefer_vs_readers", *fields)
    for label, totals in sorted(tallies.items()):
        print(label, *(totals[f] for f in fields))


def writers(rows: list[Match], votes: Judgments, method: str) -> None:
    """Separate a change of span from a change of internal letters only."""
    tallies: dict[str, Counter[str]] = defaultdict(Counter)
    for row in rows:
        p, q = row.guesses["prefer"], row.guesses[method]
        label = "identical" if p == q else relation(p.start, q.start)
        t = tallies[label]
        t["n"] += 1
        t["same_letters"] += p.spelling == q.spelling
        a = row.shown.accepted()
        b = votes[row.case.choices[method]].accepted()
        t["wins"] += a and not b
        t["losses"] += b and not a
        for key, proposal in (("prefer", p), (method, q)):
            start, spelling, _ = compare(proposal, row.reference())
            t[key + "_start"] += start
            t[key + "_spelling"] += spelling
    fields = (
        "n",
        "same_letters",
        "wins",
        "losses",
        "prefer_start",
        method + "_start",
        "prefer_spelling",
        method + "_spelling",
    )
    print("prefer_vs_" + method, *fields)
    for label, totals in sorted(tallies.items()):
        print(label, *(totals[f] for f in fields))


def later(rows: list[Match], articles: Articles) -> None:
    """Intersect later appearances with the two readings only after scoring."""
    tallies: dict[str, Counter[str]] = defaultdict(Counter)
    for row in rows:
        c = row.case
        p = row.guesses["prefer"]
        if p.spelling not in nearby(articles, c).reuse.after:
            continue
        t = tallies["exact" if c.choices["prefer"] == c.choices["author"] else "miss"]
        accepted = row.shown.accepted()
        _, spelling, pair = compare(p, row.reference())
        t["n"] += 1
        t["accepted"] += accepted
        t["also_spelling"] += accepted and spelling
        t["also_start"] += accepted and pair
    fields = ("n", "accepted", "also_spelling", "also_start")
    print("later_use", *fields)
    for label, totals in sorted(tallies.items()):
        print(label, *(totals[f] for f in fields))


def inspect(row: Match, votes: Judgments, articles: Articles) -> None:
    """Trace a selected example from the two stored assignments and the source."""
    c = row.case
    p = c.choices["prefer"]
    short = row.guesses["prefer"].spelling
    page = articles.by_row(c.row)
    info = nearby(articles, c)
    print(c.page, page.title, c.row, c.column)
    print(p.line(1).split("\t")[1])
    for key in METHODS:
        d = c.choices[key]
        print(key, d.ending, " ".join(v.grade + str(v.begin) for v in votes[d]))
    print("starts and spellings", row.guesses)
    print("without suggestions", *row.blind)
    print("earlier", short in info.reuse.before, "later", short in info.reuse.after)
    if short in info.reuse.after:
        for i, text in enumerate(articles.paragraphs(page), page.first):
            if i < c.row:
                continue
            words = text.split()
            start = c.column + 3 if i == c.row else 0
            for j in range(start, len(words)):
                if words[j] == short and words[max(j - 1, 0) : j + 2] != [
                    "(",
                    short,
                    ")",
                ]:
                    print("later row", i, " ".join(words[max(j - 3, 0) : j + 4]))


def run(pages: list[str]) -> None:
    """Give the exploratory tables and optionally individual examples."""
    rows = collect()
    items = distinct(row.case for row in rows)
    saved = Path(__file__).with_name("test.tsv")
    votes = read(items, "test", saved.read_text(encoding="utf-8"))
    readers(rows)
    for key in ("equal", "skip"):
        writers(rows, votes, key)
    articles = Articles("test")
    later(rows, articles)
    if pages:
        by_id = {r.case.page: r for r in rows}
        for page in pages:
            inspect(by_id[page], votes, articles)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("pages", nargs="*")
    run(cli.parse_args().pages)
