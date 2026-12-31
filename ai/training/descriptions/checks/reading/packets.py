"""Blind candidates by text and assign each to two independent reading packets."""

from __future__ import annotations

import json
from collections import Counter
from hashlib import sha256
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.checks.reading.draw import order

if TYPE_CHECKING:
    from collections.abc import Iterable, Sequence
    from pathlib import Path

    from ai.training.descriptions.checks.reading.draw import Page, Selection

MAX_CARDS = 56
type Group = tuple[int, str]


class Ticket(NamedTuple):
    """Only three fields leave the evaluator."""

    key: str
    reader: int
    page: int
    paragraph: str
    proposal: str

    def line(self) -> str:
        """Show one whole visible source and just one case-folded label."""
        return json.dumps((self.key, self.paragraph, self.proposal)) + "\n"


def distinct(p: Page) -> set[str]:
    """Assign one pair of readings even when several writers agree."""
    return {x.text for x in p.options.values() if x.text}


def assign(split: str, pages: Sequence[Page]) -> list[list[Ticket]]:
    """Give readers evenly sized lists, with no other candidates for that page."""
    uses = [2 * len(distinct(p)) for p in pages]
    limit = max(max(uses, default=0), (sum(uses) + MAX_CARDS - 1) // MAX_CARDS)
    bins: list[list[Ticket]] = [[] for _ in range(limit)]
    lengths = [0] * limit
    for p in sorted(pages, key=lambda p: order("visit", split, p.article.page)):
        a = p.article
        choices = sorted(distinct(p), key=lambda s: order("mix", split, a.page, s))
        readers = sorted(
            range(limit),
            key=lambda i: (len(bins[i]), lengths[i], order("reader", split, a.page, i)),
        )
        for text in choices:
            for _ in range(2):
                i = readers.pop(0)
                key = order("ticket", split, a.page, i, text)[:12]
                bins[i].append(Ticket(key, i, a.page, a.text, text))
                lengths[i] += len(a.text) + len(text)
    for group in bins:
        group.sort(key=lambda x: order("display", split, x.key))
    return bins


def verify(pages: Sequence[Page], groups: Sequence[Sequence[Ticket]]) -> None:
    """Require a one-to-one accounting of every candidate and reading."""
    expected: Counter[Group] = Counter()
    by_id = {}
    for p in pages:
        by_id[p.article.page] = p
        for text in distinct(p):
            expected[(p.article.page, text)] += 2
    if len(by_id) != len(pages):
        raise ValueError("Repeated article")
    if len({p.article.key() for p in pages}) != len(pages):
        raise ValueError("Repeated subject")
    if len({p.article.text.casefold() for p in pages}) != len(pages):
        raise ValueError("Repeated displayed paragraph")
    tickets: set[str] = set()
    actual: Counter[Group] = Counter()
    for i, group in enumerate(groups):
        if not 0 < len(group) <= MAX_CARDS:
            raise ValueError("Unexpected packet size")
        articles: set[int] = set()
        for t in group:
            p = by_id[t.page]
            if t.key in tickets or t.page in articles or t.reader != i:
                raise ValueError("Repeated ticket, context or reader")
            if t.proposal not in distinct(p) or t.paragraph != p.article.text:
                raise ValueError("Invalid displayed card")
            actual[(t.page, t.proposal)] += 1
            tickets.add(t.key)
            articles.add(t.page)
    if expected != actual:
        raise ValueError("Wrong number of readings")


def materials(
    panels: Sequence[Selection],
    pages: Sequence[Page],
    groups: Sequence[Sequence[Ticket]],
) -> Iterable[tuple[str, str]]:
    """Keep correspondence and ordering private until judgments are returned."""
    verify(pages, groups)
    trials = {p.article.page: p for p in pages}
    key = ["ticket\treader\tordinal\tpage\tcohort\texchange_page\ttags\troles\n"]
    for i, group in enumerate(groups):
        yield f"p{i}.jsonl", "".join(t.line() for t in group)
        for t in group:
            p = trials[t.page]
            roles = sorted(
                f"{name}.{x.state}"
                for name, x in p.options.items()
                if x.text == t.proposal
            )
            key.append(
                f"{t.key}\t{i}\t{p.article.index}\t{t.page}\t{p.panel}\t{p.donor}\t{','.join(p.tags)}\t{','.join(roles)}\n"
            )
    yield "private.tsv", "".join(key)
    out = ["cohort\trequested\teligible\tavailable\tenrolled\n"]
    out.extend("\t".join(map(str, p)) + "\n" for p in panels)
    yield "pools.tsv", "".join(out)


def seal(work: Path, files: Iterable[tuple[str, str]], *, check: bool) -> str:
    """Refuse to alter sent cards. In check mode all files must already exist."""
    manifest = []
    if not check:
        work.mkdir(exist_ok=True, parents=True)
    for name, data in files:
        content = data.encode()
        dest = work / name
        if check or dest.exists():
            if dest.read_bytes() != content:
                raise ValueError(f"Different material at {dest}")
        else:
            dest.write_bytes(content)
        manifest.append(f"{sha256(content).hexdigest()}  {name}\n")
    return "".join(manifest)
