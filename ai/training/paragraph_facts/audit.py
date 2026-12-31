"""Trace availability of the reference spellings and changes in the chosen answer."""

from __future__ import annotations

import argparse
from collections import Counter
from itertools import pairwise
from typing import TYPE_CHECKING

from ai.training.corpus.articles.lookup import Articles
from ai.training.corpus.encyclopedia import tokenize
from ai.training.paragraph_facts.run import LIMITS
from ai.training.paragraph_facts.score import by_title, cases
from ai.training.paragraph_facts.write import Article, from_opening

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.paragraph_facts.learn import Document
    from ai.training.paragraph_facts.score import Item

STAGES = (
    "title",
    "lead",
    "body only",
    "page",
    "capital",
    "predecessor",
    "word",
    "year",
    "either",
    "joint",
    "selected",
)
DEPTH = ["lead", *(f"through{n}" for n in LIMITS), "both"]


def stages(q: Item, rows: Document, page: Article) -> set[str]:
    """Ask which restrictions can rule out all occurrences of the expected spelling."""
    out = set[str]()
    if not q.page:
        return out
    out.add("title")
    key = q.key.city[q.side]
    role = q.answer.role
    if not role or not q.answer.spells:
        raise ValueError("Missing role")
    present = [f" {key} " in f" {row.casefold()} " for row in rows]
    if any(present):
        out.update(("page", "lead" if present[0] else "body only"))
    for span in page.intervals:
        if span.name.casefold() != key:
            continue
        out.add("capital")
        if span.before != role.left:
            continue
        out.add("predecessor")
        word = page.closest(span, role.proposed, "sentence", 1)
        year = page.closest(span, q.year(), "sentence", 0)
        if word is not None:
            out.update(("word", "either"))
        if year is not None:
            out.update(("year", "either"))
        if word is not None and year is not None:
            out.add("joint")
    if q.correct():
        out.add("selected")
    chain = ["selected", "either", "predecessor", "capital", "page"]
    if any(s in out and not set(chain[i:]) <= out for i, s in enumerate(chain)):
        raise ValueError("Selected a spelling without all necessary witnesses")
    return out


def replay(item: Item, rows: Document, page: Article) -> None:
    """Check every chosen name against its actual occurrence and allowed unit."""
    role = item.answer.role
    if not role:
        raise ValueError("Missing cue")
    if not item.page:
        if rows or item.answer.choices or item.answer.spells:
            raise ValueError("Unmatched title has evidence")
        return
    dates = from_opening(rows, role)
    if item.answer.spells != dates:
        raise ValueError("Decimal displacement changed")
    for method in ("both", "word", "lead", "number"):
        partial = rows[:1] if method == "lead" else rows
        book = Article(partial) if method == "lead" else page
        origin = "" if method == "number" else role.proposed
        year = "" if method == "word" else from_opening(partial, role).chosen().value
        expected = book.choose(origin, role.left, year)
        selected = item.answer.choices[method]
        if expected != selected:
            raise ValueError("Changed unit")
        if selected:
            span = selected.name
            i = span.token
            j = i + span.stop - span.start
            if partial[span.paragraph].split()[i:j] != span.name.split():
                raise ValueError("Displaced name")


def record(q: Item) -> tuple[str, ...]:
    """Show exact spelling changes as a compact diagnostic."""
    item = q.answer.choices["both"]
    return (
        q.code,
        q.page,
        q.request.title,
        str(q.side),
        q.key.city[q.side],
        q.word("word"),
        q.word("both"),
        q.year(),
        str(item.name.paragraph if item else "-"),
    )


def verified(counts: Counter[tuple[str, int]]) -> Iterator[Item]:
    """Check observed positions before using their labels."""
    books = Articles("train")
    for a, b, c, d in by_title(list(cases("title", 1))):
        rows: Document = ()
        if a.page:
            p = books.by_id(a.page)
            if p.title.casefold() != tokenize(a.request.title).casefold():
                raise ValueError("Title mismatch")
            rows = tuple(books.paragraphs(p))
        page = Article(rows)
        earlier = stages(a, rows, page)
        later = stages(b, rows, page)
        for i, group in enumerate((earlier, later, earlier & later)):
            counts.update((name, i) for name in group)
        for q, alt in ((a, c), (b, d)):
            replay(q, rows, page)
            if (q.answer.spells, q.word("both")) != (
                alt.answer.spells,
                alt.word("both"),
            ):
                raise ValueError("Wording changes the retrieved evidence")
            if q.page:
                yield q


def audit(*, trace: bool) -> None:
    """Count paired opportunities and distinguish repairs from new answers."""
    counts: Counter[tuple[str, int]] = Counter()
    how: Counter[tuple[int, str, bool]] = Counter()
    year: Counter[tuple[bool, bool]] = Counter()
    gains: Counter[tuple[str, bool, int]] = Counter()
    depths: Counter[tuple[str, str, int]] = Counter()
    for q in verified(counts):
        choice = q.answer.choices["both"]
        if choice:
            kind = (
                "year only"
                if choice.anchor is None
                else "word only"
                if choice.number is None
                else "joint"
            )
            how[(q.side, kind, q.correct())] += 1
        y = q.key.when[q.side]
        year[(q.year("opening") == y, q.year() == y)] += 1
        for m in ("word", "lead", "opening", "crossed", "paragraph", "flat"):
            if q.word(m) != q.word("both"):
                gains[(m, bool(q.word(m)), q.changed(m))] += 1
        for m, n in pairwise(DEPTH):
            if q.word(m) != q.word(n):
                depths[(m, n, int(q.correct(n)) - int(q.correct(m)))] += 1
        if trace and q.changed("word"):
            print(*record(q), sep="\t")
    print("stage", "birth", "death", "both")
    for stage in STAGES:
        print(stage, *(counts[(stage, k)] for k in range(3)))
    print("chosen by side, supporting observations and exactness")
    for tag in sorted(how):
        print(*tag, how[tag])
    print("opening and final year exact", dict(year))
    print("changes by comparison, previously answered, lost, unchanged score, gained")
    for key in sorted({(m, given) for m, given, _ in gains}):
        print(*key, *(gains[(*key, k)] for k in (-1, 0, 1)))
    print("progressive truncation, lost, unchanged score, gained")
    for key in pairwise(DEPTH):
        print(*key, *(depths[(*key, k)] for k in (-1, 0, 1)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trace", action="store_true")
    audit(trace=parser.parse_args().trace)
