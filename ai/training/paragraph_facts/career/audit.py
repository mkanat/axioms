"""After scoring, separate effects by interval and check each proposal's source."""

from __future__ import annotations

from collections import Counter
from itertools import pairwise
from typing import TYPE_CHECKING

from ai.training.corpus.articles.lookup import Articles
from ai.training.paragraph_facts.career.discover import year
from ai.training.paragraph_facts.career.predict import BLANK, LIMIT
from ai.training.paragraph_facts.career.score import load

if TYPE_CHECKING:
    from ai.training.paragraph_facts.career.score import Item


def check_source(pages: Articles, item: Item) -> str:
    """Verify the selected positions and return the text after the interval."""
    choice = item.choice
    if not item.page or not 0 <= choice.row < LIMIT:
        raise ValueError("Absent source")
    text = pages.paragraphs(pages.by_id(item.page))[choice.row]
    words = text.casefold().split()
    tail = words[words.index(choice.origin) :]
    a, b = choice.both
    if a not in tail or b not in tail:
        raise ValueError("Missing proposed year")
    u, v = choice.form
    if not u:
        return ""
    _, observed, rest = (" " + " ".join(tail) + " ").partition(f" {u} {a} {v} {b} ")
    if not observed:
        raise ValueError("Missing interval")
    return rest


def audit() -> None:
    """Check literal support on the recorded row and count same-subject changes."""
    pages = Articles("train")
    items = load()
    forms = sorted({x.choice.form for x in items} - {BLANK})
    later = 0
    for item in items:
        choice = item.choice
        if choice.both == BLANK:
            continue
        rest = check_source(pages, item)
        if (
            choice.form == ("(", "\N{EN DASH}")
            and item.target[0] != item.target[1]
            and not item.hit()
            and item.hit("basic")
        ):
            later += any(x == "(" and year(y) for x, y in pairwise(rest.split()))
    print("verified proposals", sum(x.choice.both != BLANK for x in items))
    distinct = [x for x in items if x.target[0] != x.target[1]]
    print("parenthesis losses followed by another opening parenthesis and year", later)
    print("form changed gain loss")
    for pair in forms:
        effects = Counter(
            int(x.hit()) - int(x.hit("basic"))
            for x in distinct
            if x.choice.form == pair and x.choice.both != x.choice.basic
        )
        print(pair, effects.total(), effects[1], effects[-1])


if __name__ == "__main__":
    audit()
