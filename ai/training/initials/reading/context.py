"""Check which locally plausible spellings the author actually used in the same article."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import Articles
from ai.training.initials.again import uses
from ai.training.initials.inventory import following
from ai.training.initials.reading.packet import METHODS, N, cases, distinct, packets
from ai.training.initials.reading.rate import read
from ai.training.initials.scan import Example

if TYPE_CHECKING:
    from ai.training.initials.again import Uses
    from ai.training.initials.reading.packet import Case, Display
    from ai.training.initials.reading.rate import Judgments


class Context(NamedTuple):
    """Keep literal evidence outside the two displayed positions."""

    case: Case
    reuse: Uses
    quoted: bool
    doubled: bool
    actual: str


def nearby(article: Articles, c: Case) -> Context:
    """Check author text, punctuation, omitted left context and earlier or later use."""
    page = article.by_row(c.row)
    rows = [line.split() for line in article.paragraphs(page)]
    line = rows[c.row - page.first]
    j = c.column
    e = Example(c.row, j, tuple(line[max(0, j - 12) : j]), tuple(line[j + 1 : j + 7]))
    author = c.choices["author"]
    if (
        page.page != c.page
        or e.prior != author.left
        or following(e.later, 2) != author.ending
    ):
        raise ValueError("Incorrect article, opening or continuation")
    snippets = [
        *author.left,
        *(w for v in c.choices.values() for w in v.ending.split()),
    ]
    quoted = bool({"'", '"'} & set(snippets))
    doubled = any(
        " ' ' " in f" {' '.join(d.left)} ( {d.ending} " for d in c.choices.values()
    )
    preferred = c.choices["prefer"].ending.partition(" ")[0]
    actual = category(e, preferred)
    return Context(c, uses(rows, page.first, e), quoted, doubled, actual)


def category(e: Example, word: str) -> str:
    """Separate matching initials followed by a different token from unrelated text."""
    if e.answer():
        return "exact" if e.answer() == word else "different_short"
    first = e.later[0] if e.later else ""
    if first == word:
        return "same_first"
    if 2 <= len(first) <= 7 and first.isascii() and first.isalpha() and first.isupper():
        return "other_uppercase"
    return "ordinary"


def matched(d: Display, e: Display) -> bool:
    """Require a different spelling that has precisely the same short form length."""
    return (
        d.short()
        and e.short()
        and len(d.ending) == len(e.ending)
        and d.ending != e.ending
    )


def comparisons(data: list[Context], judgments: Judgments) -> None:
    """Separate changes of letter identity from differences of length or form."""
    print("against subset n prefer other wins losses")
    for key in METHODS[1:]:
        tallies: dict[str, Counter[str]] = defaultdict(Counter)
        for q in data:
            c = q.case
            p, d = c.choices["prefer"], c.choices[key]
            groups = ["full"]
            if not q.quoted:
                groups.append("quote_free")
            if p != d:
                groups.append("changed")
                if d.short():
                    groups.append("both_short")
                if matched(p, d):
                    groups.append("same_length")
            for g in groups:
                t = tallies[g]
                a = judgments[p].accepted()
                b = judgments[d].accepted()
                t["n"] += 1
                t["prefer"] += a
                t["other"] += b
                t["wins"] += a and not b
                t["losses"] += b and not a
        for name, totals in tallies.items():
            print(
                key,
                name,
                *(totals[k] for k in ("n", "prefer", "other", "wins", "losses")),
            )


def reference(data: list[Context], judgments: Judgments) -> None:
    """Count each article once, stratifying by true writing after proposals are final."""
    print(
        "clipped",
        sum(r.case.column > 12 for r in data),
        "start clipped",
        sum(r.case.column > 12 and r.case.begin == 1 for r in data),
        "quotes",
        sum(r.quoted for r in data),
        "double apostrophe",
        sum(r.doubled for r in data),
    )
    tallies: dict[str, Counter[str]] = defaultdict(Counter)
    for q in data:
        c = q.case
        p = c.choices["prefer"]
        v = judgments[p]
        author = judgments[c.choices["author"]]
        word = p.ending.partition(" ")[0]
        for group in ("all", q.actual, "hit" if q.actual == "exact" else "miss"):
            t = tallies[group]
            t["n"] += 1
            t["accepted"] += v.accepted()
            t["start"] += v.start() == c.begin
            t["named"] += v.named()
            t["author"] += author.accepted()
            t["both"] += v.accepted() and author.accepted()
            t["before"] += word in q.reuse.before
            t["later"] += word in q.reuse.after
            t["later_para"] += word in q.reuse.elsewhere
            t["later_accepted"] += word in q.reuse.after and v.accepted()
            t["unsupported"] += (
                word not in (q.reuse.before | q.reuse.after) and v.accepted()
            )
    fields = (
        "n",
        "accepted",
        "start",
        "named",
        "author",
        "both",
        "before",
        "later",
        "later_para",
        "later_accepted",
        "unsupported",
    )
    print("response", *fields)
    for name, results in tallies.items():
        print(name, *(results[f] for f in fields))


def sessions(split: str, rows: list[Case], judgments: Judgments) -> None:
    """Drop all comparisons involving any one session on either side."""
    by_display: dict[Display, set[str]] = defaultdict(set)
    codes = set()
    for code, items in packets(set(judgments), split):
        codes.add(code)
        for d in items:
            by_display[d].add(code)
    print("against net minimum maximum")
    for method in METHODS[1:]:
        net = 0
        removed: Counter[str] = Counter()
        for row in rows:
            p, q = row.choices["prefer"], row.choices[method]
            delta = int(judgments[p].accepted()) - int(judgments[q].accepted())
            net += delta
            for code in by_display[p] | by_display[q]:
                removed[code] += delta
        remaining = [net - removed[code] for code in codes]
        print(method, net, min(remaining), max(remaining))


def run(split: str) -> None:
    """Reopen the exact article text and compare only recorded judgments."""
    corpus = Articles(split)
    rows = cases(split)
    saved = Path(__file__).with_name(split + ".tsv")
    judgments = read(distinct(rows), split, saved.read_text(encoding="utf-8"))
    data = [nearby(corpus, c) for c in rows]
    reference(data, judgments)
    comparisons(data, judgments)
    sessions(split, rows, judgments)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--split", choices=N, default="dev")
    run(cli.parse_args().split)
