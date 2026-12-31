"""Compare frozen predictions with author text, accounting for repeated paragraphs."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from itertools import groupby
from typing import TYPE_CHECKING

from ai.training.corpus.articles.lookup import Articles
from ai.training.corpus.articles.overlap import OUT as OVERLAP
from ai.training.corpus.articles.overlap import read
from ai.training.parallel.articles.history.donor import contexts
from ai.training.parallel.articles.history.run import panels
from ai.training.parallel.articles.origins import END, LIMIT

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.parallel.align import Row
    from ai.training.parallel.articles.history.run import Panel
    from ai.training.parallel.articles.origins import Prompt


def words(tokens: Row) -> Row:
    """Ignore punctuation, numbers and case in the auxiliary reuse audit."""
    return tuple(w.casefold() for w in tokens if w.casefold().isalpha())


def contains(text: Row, segment: Row) -> bool:
    """Check contiguous words within one paragraph."""
    letters = words(text)
    return any(
        letters[i : i + len(segment)] == segment
        for i in range(len(letters) - len(segment) + 1)
    )


def labels(
    q: Prompt,
    p: Panel,
    ref: Row,
    earlier: dict[int, Row],
    omit: set[int],
) -> Iterator[str]:
    """Form the main and diagnostic comparisons without changing predictions."""
    yield "all"
    if q.row in omit or q.previous in omit:
        return
    yield "pair"
    if not omit.isdisjoint(p.sources):
        return
    yield "clear"
    if len(p.sources) > 1:
        yield "multiple"
    if len(ref) >= 3:
        yield "three"
    if len(ref) == LIMIT:
        yield "six"
        if END not in ref:
            yield "six-text"
    alpha = sum(w.isalpha() for w in q.start)
    lower = sum(w.isalpha() and w.islower() for w in q.start)
    if alpha * 3 >= 2 * len(q.start) and lower >= 12:
        yield "lowercase"
    if p.support >= 2:
        yield "confirmed"
    if p.distinct >= 2:
        yield "varied"
    letters = words(ref)
    if len(letters) >= 2:
        yield "words"
        if not any(contains(text, letters) for text in (*earlier.values(), q.start)):
            yield "unseen"
            if p.distinct >= 2:
                yield "varied-unseen"


class Totals:
    """Retain paired outcomes by page as well as totals by opening."""

    def __init__(self) -> None:
        """Start all paired counts at zero."""
        self.rows: set[int] = set()
        self.pages: Counter[str] = Counter()
        self.exact: Counter[str] = Counter()
        self.short: Counter[str] = Counter()
        self.third: Counter[str] = Counter()
        self.fold: Counter[str] = Counter()
        self.changed: Counter[str] = Counter()
        self.wins: Counter[str] = Counter()
        self.losses: Counter[str] = Counter()
        self.gains: dict[str, Counter[str]] = defaultdict(Counter)
        self.available = 0
        self.eligible = 0

    def observe(self, page: str, p: Panel, ref: Row) -> None:
        """Credit the exact reference, including the position of End if in range."""
        self.rows.add(p.row)
        self.pages[page] += 1
        self.available += ref in p.available
        self.eligible += ref in p.eligible
        answer = p.answers["agreement"]
        for name, t in p.answers.items():
            self.exact[name] += t == ref
            self.short[name] += t[0] == ref[0]
            self.third[name] += len(ref) >= 3 and t[:3] == ref[:3]
            self.fold[name] += " ".join(t).casefold() == " ".join(ref).casefold()
            self.changed[name] += t != answer
            self.wins[name] += answer == ref != t
            self.losses[name] += answer != ref == t
            self.gains[name][page] += (answer == ref) - (t == ref)

    def show(self, label: str) -> None:
        """Display the denominators for each method, including earlier openings."""
        print(
            label,
            self.pages.total(),
            len(self.rows),
            len(self.pages),
            self.available,
            self.eligible,
            *self.exact.values(),
        )

    def paired(self, label: str) -> None:
        """Give each article one unit of weight and remove large contributors."""
        print(
            label,
            "method changed wins losses better worse gain_pp without_top1 without_top10 without_best top_gain_page",
        )
        sizes = [article for article, _ in self.pages.most_common(10)]
        for name, values in self.gains.items():
            total = values.total()
            if total != self.wins[name] - self.losses[name]:
                raise ValueError("Inconsistent paired counts")
            mean = sum(v / self.pages[pg] for pg, v in values.items()) / len(self.pages)
            best = max(values, key=lambda pg: values[pg])
            print(
                name,
                self.changed[name],
                self.wins[name],
                self.losses[name],
                sum(v > 0 for v in values.values()),
                sum(v < 0 for v in values.values()),
                round(100 * mean, 4),
                total - values[sizes[0]],
                total - sum(values[x] for x in sizes),
                total - values[best],
                best,
            )


def score(split: str) -> None:
    """Join by opening in exact order and read author answers only here."""
    text = Articles(split)
    omit = {r for r, m in read(OVERLAP / f"{split}.tsv") if m.width >= 32 or m.whole}
    stats: dict[str, Totals] = defaultdict(Totals)
    tagged = zip(contexts(split), panels(split), strict=True)
    last = (-1, -1)
    for page, group in groupby(tagged, key=lambda item: item[0][0].page):
        record = text.by_id(page)
        rows = text.paragraphs(record)
        for (q, earlier), p in group:
            if q.key() <= last or q.key() != (p.row, p.cut):
                raise ValueError("Missing, repeated or out of order prediction")
            truth = tuple(rows[p.row - record.first].split())
            if truth[: p.cut] != q.start or END in truth:
                raise ValueError("Visible prefix mismatch or boundary collision")
            if (
                p.source not in p.sources
                or not set(p.sources) <= earlier.keys()
                or len(set(p.sources)) != len(p.sources)
            ):
                raise ValueError("Invalid source paragraph")
            ref = (*truth[p.cut :], END)[:LIMIT]
            for label in labels(q, p, ref, earlier, omit):
                stats[label].observe(page, p, ref)
                if label == "clear" and last[0] != p.row:
                    stats["first-cut"].observe(page, p, ref)
            last = q.key()
    print("group cuts paragraphs pages available eligible", *stats["all"].exact)
    for label, s in stats.items():
        s.show(label)
    print("first", *stats["clear"].short.values())
    print("third", *stats["three"].third.values())
    print("casefold", *stats["clear"].fold.values())
    for label in ("clear", "first-cut", "multiple", "six", "lowercase", "unseen"):
        if label in stats:
            stats[label].paired(label)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--split", choices=["dev", "test"], default="dev")
    score(cli.parse_args().split)
