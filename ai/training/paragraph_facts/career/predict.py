"""Complete two requests using the same passage and contrasting positions."""

from __future__ import annotations

import json
from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import Articles
from ai.training.paragraph_facts.career.discover import (
    OUTPUT,
    RULES,
    TOPIC,
    Alignment,
    nearby,
    year,
)
from ai.training.paragraph_facts.run import lookup, replacements
from ai.training.paragraph_facts.transfer.discover import subjects

if TYPE_CHECKING:
    from ai.training.paragraph_facts.career.discover import Pair
    from ai.training.paragraph_facts.learn import Document

BLANK = ("", "")
LIMIT = 5


class Rules(NamedTuple):
    """Keep the positions and the intervening Masses inferred on other pages."""

    origins: tuple[str, ...]
    cues: Pair
    reverse: bool
    forms: frozenset[Pair]

    @classmethod
    def read(cls) -> Rules:
        """Recover the order from the winning pair of counts."""
        data = json.loads(RULES.read_text(encoding="utf-8"))
        best = Alignment(*data["origins"][0])
        return cls(
            tuple(row[1] for row in data["origins"]),
            (best.cues[0], best.cues[1]),
            best.reverse(),
            frozenset((p, q) for (p, q), _, _ in data["intervals"]),
        )


class Choice(NamedTuple):
    """Trace both positions and a possible shorter interval to one paragraph."""

    basic: Pair = BLANK
    both: Pair = BLANK
    row: int = -1
    origin: str = ""
    form: Pair = BLANK


def ends(dates: list[str]) -> Pair:
    """Use a single occupant for both positions if only one is present."""
    return (dates[0], dates[-1]) if dates else BLANK


def choose(rows: list[list[str]], rules: Rules) -> Choice:
    """Prefer the earliest paragraph, strongest origin and earliest known frame."""
    for j, words in enumerate(rows):
        places = [i for i, w in enumerate(words) if year(w)]
        if not places:
            continue
        for origin in rules.origins:
            if origin not in words[: places[-1]]:
                continue
            start = words.index(origin)
            options = [i for i in places if i > start]
            values = [words[i] for i in options]
            basic = ends(values)
            form = BLANK
            both = basic
            for i in options:
                if i + 2 < len(words) and year(words[i + 2]):
                    key = words[i - 1], words[i + 1]
                    if key in rules.forms:
                        form = key
                        both = words[i], words[i + 2]
                        break
            if rules.reverse:
                basic, both = basic[::-1], both[::-1]
            return Choice(basic, both, j, origin, form)
    return Choice()


def after(rows: list[list[str]], start: str) -> Pair:
    """Read outer years in the first paragraph with years following a fixed origin."""
    found = False
    for row in rows:
        words = row
        if not found:
            _, mark, rest = (" " + " ".join(words) + " ").partition(f" {start} ")
            if not mark:
                continue
            found = True
            words = rest.split()
        values = [w for w in words if year(w)]
        if values:
            return ends(values)
    return BLANK


def compare(
    rows: Document, rules: Rules
) -> tuple[Choice, dict[str, Pair], list[int], list[list[str]]]:
    """Keep availability and all comparisons without opening any reference table."""
    words = [row.casefold().split() for row in rows]
    window = words[:LIMIT]
    choice = choose(window, rules)
    years = years_in(words)
    opening = years_in(window[:1])
    popular = Counter(years).most_common(1)
    freq = popular[0][0] if popular else ""
    close = sorted(nearby(rows), key=lambda t: abs(t[1]))
    a, b = (next((y for w, _, y in close if w == q), "") for q in rules.cues)
    # Skip the first two dates of the opening, as in the earlier lifetime study.
    rest = opening[2:]
    for row in window[1:]:
        if rest:
            break
        rest = [w for w in row if year(w)]
    table = {
        "both": choice.both,
        "basic": choice.basic,
        "lead": choice.both if choice.row == 0 else BLANK,
        "one": choose(window, rules._replace(origins=rules.origins[:1])).both,
        "raw": ends(opening),
        "skip_two": ends(rest),
        "parenthesis": after(window, ")"),
        "topic": after(window, TOPIC.casefold()),
        "popular": (freq, freq),
        "near": (a, b),
        "crossed": choice.both[::-1],
    }
    present = [sum(row.count(q) for q in rules.cues) for row in words]
    coverage = [sorted(set(part)) for part in (opening, years_in(window), years)]
    return choice, table, [sum(present[:1]), sum(present)], coverage


def years_in(rows: list[list[str]]) -> list[str]:
    """Preserve the original order and multiplicities."""
    return [w for row in rows for w in row if year(w)]


def predict() -> None:
    """Retain every name and circulate predictions among matched headings."""
    names = subjects()
    rules = Rules.read()
    books = Articles("train")
    pages = lookup(books, names)
    others = replacements(pages)
    predictions = {
        key: compare(tuple(books.paragraphs(pages[key])) if key in pages else (), rules)
        for key in names
    }
    with OUTPUT.open("w", encoding="utf-8") as stream:
        for key, (choice, table, present, coverage) in predictions.items():
            page = pages[key].page if key in pages else ""
            other = others.get(key, "")
            table["displaced"] = predictions[other][0].both if other else BLANK
            record = key, page, other, choice, table, present, coverage
            print(json.dumps(record, separators=(",", ":")), file=stream)
    print(len(predictions), "subjects", len(pages), "matching headings")


if __name__ == "__main__":
    predict()
