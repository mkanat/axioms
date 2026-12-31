"""Audit two required word origins before comparing predictions with authors."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict, deque
from typing import TYPE_CHECKING

from ai.training.corpus.articles.overlap import OUT as OVERLAP
from ai.training.corpus.articles.overlap import read
from ai.training.corpus.articles.prepare import DEST
from ai.training.parallel.articles.history.synthesis.construct import predict, readings
from ai.training.parallel.articles.history.synthesis.project import (
    WINDOW,
    History,
    after,
)
from ai.training.parallel.articles.history.synthesis.seen import phrases, seen
from ai.training.parallel.articles.origins import END, LIMIT

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.parallel.align import Row
    from ai.training.parallel.articles.history.synthesis.construct import Reading


def audit(p: Reading, h: History) -> None:
    """Require word witnesses in distinct rows with no alternative shared row."""
    if predict(h, p.page, p.row, p.start) != p:
        raise ValueError("Prediction mismatch")
    j = p.winner
    output = p.answers["join"]
    first = output[0].casefold()
    second = output[j.stop - 1].casefold()
    if not first.isalpha() or not second.isalpha() or first == second:
        raise ValueError("Need two different words")
    prefix = {x.casefold() for x in p.start}
    if first in prefix or second in prefix:
        raise ValueError("Word already visible in prefix")
    if first not in h.letters[j.s] or second not in h.letters[j.a]:
        raise ValueError("Missing word source")
    if any({first, second} <= words for words in h.letters.values()):
        raise ValueError("Both words available from one paragraph")
    if not set(p.donors) <= h.text.keys() or not 2 <= j.stop <= LIMIT:
        raise ValueError("Unverified evidence")


def replay(split: str) -> Iterator[tuple[Reading, Row]]:
    """Recreate the proposals before reading their target paragraph."""
    stream = readings(split)
    p = next(stream, None)
    recent: deque[tuple[int, Row]] = deque(maxlen=WINDOW)
    page = ""
    with (
        (DEST / f"{split}.ids").open(encoding="utf-8") as ids,
        (DEST / f"{split}.txt").open(encoding="utf-8") as text,
    ):
        for i, line in enumerate(ids):
            if line != page:
                recent.clear()
                page = line
            pending: list[Reading] = []
            if p is not None and p.row == i:
                h = History()
                for n, tokens in recent:
                    h.add(n, tokens)
                while p is not None and p.row == i:
                    if p.page != page.strip() or (
                        pending and len(p.start) <= len(pending[-1].start)
                    ):
                        raise ValueError("Wrong article or cut order")
                    audit(p, h)
                    pending.append(p)
                    p = next(stream, None)
            row = tuple(next(text).split())
            for item in pending:
                cut = len(item.start)
                if row[:cut] != item.start:
                    raise ValueError("Changed prefix")
                yield item, after(row, cut)
            recent.append((i, row))
        if text.read(1) or p is not None:
            raise ValueError("Unmatched predictions or text")


def groups(p: Reading, exclude: set[int]) -> Iterator[str]:
    """Apply all overlap exclusions after choosing the output."""
    yield "all"
    strong = p.winner.strong()
    if strong:
        yield "selected"
    if p.row in exclude or not exclude.isdisjoint(p.donors):
        return
    yield "clear"
    if not strong:
        yield "weaker"
        return
    yield "primary"
    yield "together" if p.winner.r == p.winner.s else "separate"
    if p.winner.u != p.winner.v:
        yield "unequal"
    if p.winner.prefix >= 4:
        yield "four"
    if p.winner.left:
        yield "left"


class Outcomes:
    """Retain paired and article-level outcomes at one defined horizon."""

    def __init__(self) -> None:
        """Initialize counts by method and page."""
        self.pages: Counter[str] = Counter()
        self.rows: set[int] = set()
        self.wins: Counter[str] = Counter()
        self.losses: Counter[str] = Counter()
        self.hits: Counter[str] = Counter()
        self.gain: dict[str, Counter[str]] = defaultdict(Counter)
        self.absent = 0
        self.novel = 0
        self.possible = 0

    def observe(self, p: Reading, ref: Row, n: int, *, absent: bool) -> None:
        """Keep the same stopping position for all methods on this opening."""
        self.pages[p.page] += 1
        self.rows.add(p.row)
        correct = p.answers["join"][:n] == ref[:n]
        self.absent += absent
        self.novel += absent and correct
        self.possible += any(t[:n] == ref[:n] for t in p.eligible)
        for name, t in p.answers.items():
            hit = t[:n] == ref[:n]
            self.hits[name] += hit
            self.wins[name] += correct and not hit
            self.losses[name] += hit and not correct
            self.gain[name][p.page] += correct - hit

    def show(self, label: str) -> None:
        """Report coverage and unweighted opening counts."""
        print(
            label,
            self.pages.total(),
            len(self.rows),
            len(self.pages),
            self.possible,
            *self.hits.values(),
            self.absent if label != "three" else "-",
            self.novel if label != "three" else "-",
        )

    def paired(self, label: str) -> None:
        """Check dependence on high-volume pages."""
        print(label, "method wins losses better worse macro_pp without_largest_gain")
        for name, deltas in self.gain.items():
            mean = sum(d / self.pages[page] for page, d in deltas.items()) / len(
                self.pages
            )
            print(
                name,
                self.wins[name],
                self.losses[name],
                sum(d > 0 for d in deltas.values()),
                sum(d < 0 for d in deltas.values()),
                round(100 * mean, 4),
                deltas.total() - max(deltas.values()),
            )


def assess(split: str) -> None:
    """Report exact whole-window and proof-length predictions separately."""
    trained = seen(split)
    omit = {r for r, m in read(OVERLAP / f"{split}.tsv") if m.width >= 32 or m.whole}
    totals: dict[str, Outcomes] = defaultdict(Outcomes)
    widths: Counter[int] = Counter()
    last = None
    for p, ref in replay(split):
        full, short = phrases(p)
        stop = p.winner.stop
        for group in groups(p, omit):
            totals[group].observe(p, ref, LIMIT, absent=full not in trained)
            totals[group + "-proof"].observe(p, ref, stop, absent=short not in trained)
            if group == "primary":
                widths[stop] += 1
                if p.row != last:
                    totals["first"].observe(p, ref, LIMIT, absent=full not in trained)
                if len(ref) >= 3:
                    totals["three"].observe(p, ref, 3, absent=False)
                if len(ref) == LIMIT and END not in ref:
                    totals["six-text"].observe(
                        p, ref, LIMIT, absent=full not in trained
                    )
                last = p.row
    print(
        "group cuts paragraphs pages available",
        *totals["all"].hits,
        "absent novel_hits",
    )
    for label, scores in totals.items():
        scores.show(label)
    print("proof positions", sorted(widths.items()))
    for name in ("primary", "primary-proof", "three", "six-text"):
        if name in totals:
            totals[name].paired(name)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--split", default="dev", choices=["dev", "test"])
    assess(cli.parse_args().split)
