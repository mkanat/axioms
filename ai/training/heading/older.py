"""Transfer the writer to all explicitly marked headings on held WikiText titles."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.corpus import encyclopedia, wiki
from ai.training.heading.validation import clean, marked
from ai.training.heading.writer import (
    DIRECT,
    LATER,
    LINE,
    ORDINAL,
    START,
    Writer,
    best,
)

if TYPE_CHECKING:
    from collections.abc import Iterator

type Article = list[tuple[int, str]]


def held() -> set[str]:
    """Exclude exact tokenized titles in the 2023 training split."""
    result = set()
    for split in ("dev", "test"):
        with (encyclopedia.DEST / f"{split}.titles").open(encoding="utf-8") as f:
            result.update(s.rstrip("\n").casefold() for s in f)
    with (encyclopedia.DEST / "train.titles").open(encoding="utf-8") as f:
        result.difference_update(row.rstrip("\n").casefold() for row in f)
    return result


def previous() -> Iterator[Article]:
    """Retain every original line of the first occurrence of each held title."""
    keep = held()
    article: Article | None = None
    for part in wiki.FILES:
        for heading, line in wiki.lines(part):
            if heading:
                depth, word = marked(line)
                if depth == 1:
                    if article is not None:
                        yield article
                    title = word.casefold()
                    article = [] if title in keep else None
                    keep.discard(title)
                elif article is not None:
                    article.append((depth, word))
            elif article is not None:
                article.append((0, clean(line)))
        if article is not None:
            yield article
            article = None


def propose(w: Writer, lead: str, history: list[str]) -> dict[str, str]:
    """Use the preceding marked sections with the received article opening."""
    q = w.context(lead, history)
    old = w.direct(q)
    pooled = w.align(DIRECT, LATER if history else START, q.cues)
    ordinal = w.align(ORDINAL, min(len(history), 8)) if history else pooled
    return {
        "ordinal": w.heads[best(ordinal.base, LINE).code],
        "prior": w.heads[best(old.base, LINE).code],
        "lead": w.heads[pooled.choose(LINE).code],
        "linked": w.heads[old.choose(LINE).code],
    }


def tally() -> None:
    """Compare names across the marked headings, without restricting their width."""
    w = Writer()
    panels: dict[str, Counter[str]] = defaultdict(Counter)
    pages = 0
    for article in previous():
        pages += 1
        history = []
        lead = article[0][1] if article and not article[0][0] else ""
        for i, (depth, line) in enumerate(article):
            if not depth:
                continue
            result = propose(w, lead, history)
            marks = {k: int(bool(v) and v == line) for k, v in result.items()}
            marks["n"] = 1
            marks["seen"] = int(line in w.codes)
            panels["all"].update(marks)
            panels["first" if not history else "later"].update(marks)
            panels["top" if depth == 2 else "inside"].update(marks)
            if 0 < len(line.split()) <= 6 and i + 1 < len(article):
                level, next_line = article[i + 1]
                if not level and len(next_line.split()) >= 20:
                    panels["pair"].update(marks)
            history.append(line)
    print("held", pages)
    for key, table in panels.items():
        print(key, dict(table))


if __name__ == "__main__":
    tally()
