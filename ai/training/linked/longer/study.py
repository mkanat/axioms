"""Finish after a changed Mass, comparing short, long and repeated alignments."""

from __future__ import annotations

import argparse
import json
from fractions import Fraction
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.tatoeba import digest
from ai.training.linked.continuation.panel import Prompt
from ai.training.linked.continuation.run import Catalog, continue_from, letters
from ai.training.linked.longer.book import Book
from ai.training.linked.longer.collect import OUT
from ai.training.linked.longer.panel import prompts

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.linked.longer.book import Route
    from ai.training.linked.questions import Words


class Answer(NamedTuple):
    """An exchange and the words remaining after the supplied prefix."""

    route: Route
    ending: Words

    def support(self) -> tuple[int, Fraction]:
        """Use frame count first, then shared fraction."""
        return self.route.c, self.route.q

    def fraction(self) -> tuple[Fraction, int]:
        """Prefer the fraction first in the coverage comparison."""
        return self.route.q, self.route.c


def options(
    book: Book, t: Prompt, paths: Iterable[Route], extra: Words = ()
) -> Iterator[Answer]:
    """Require an exact continuation of any extra clue and at least one word left."""
    for r in paths:
        words = book.ending(t, r)
        if words[: len(extra)] != extra:
            continue
        end = words[len(extra) :]
        if any(w[0].isalnum() for w in end):
            yield Answer(r, end)


def narrow(book: Book, r: Route) -> bool:
    """Test whether an exchange would fit within three positions on both sides."""
    return max(len(book.forms[r.x]), len(book.forms[r.y])) <= 3


def choices(book: Book, options: list[Answer]) -> dict[str, Answer | None]:
    """Choose among direct offers by the alternative rules."""

    def spelling(a: Answer) -> tuple[Fraction, int, Fraction]:
        return (letters(book.forms[a.route.x], book.forms[a.route.y]), *a.support())

    def select(values: Iterable[Answer]) -> Answer | None:
        return max(values, key=Answer.support, default=None)

    return {
        "wide": select(options),
        "short": select(a for a in options if narrow(book, a.route)),
        "repeat": select(a for a in options if a.route.c >= 2),
        "narrow": select(a for a in options if a.route.narrow >= 3),
        "reciprocal": select(
            a for a in options if (a.route.x, a.route.y) in book.reversed
        ),
        "coverage": max(options, key=Answer.fraction, default=None),
        "spelling": max(options, key=spelling, default=None),
    }


def signature(book: Book, a: Answer) -> tuple[int, int]:
    """Enough information to reconstruct each possible ending."""
    return len(book.forms[a.route.x]), a.route.y


class Witness(NamedTuple):
    """IDs of the exchanged forms, evidence and possible intermediate origin."""

    x: int
    y: int
    count: int
    share: str
    via: int | None


def describe(a: Answer) -> Witness:
    """Retain the exact fraction for reproducing the choice."""
    r = a.route
    return Witness(r.x, r.y, r.c, str(r.q), r.between)


def indirect(
    book: Book,
    query: Prompt,
    direct: set[tuple[int, int]],
    *,
    scramble: bool,
) -> tuple[list[tuple[int, int]], Answer | None, Answer | None]:
    """Return the possible endings and best two-step changes with or without direct evidence."""
    via = list(options(book, query, book.span(query, scramble=scramble)))
    best = max(via, key=Answer.fraction, default=None)
    novel = max(
        (a for a in via if signature(book, a) not in direct),
        key=Answer.fraction,
        default=None,
    )
    return sorted({signature(book, a) for a in via}), best, novel


def propose(
    book: Book, old: Catalog, query: Prompt, extra: Words = ()
) -> dict[str, object]:
    """Compare exchanges, using the original three-word method for fallback."""
    supplied = Prompt(query.source, query.prefix + extra)
    original = continue_from(old, supplied)
    steps = original.assignment.steps if original.assignment else ()
    protected = "start" in original.moves or any(not c.x or not c.y for c in steps)
    prior = min((c.coverage for c in steps), default=Fraction())
    base = original.guesses["start"]
    endings = {
        "copy": original.guesses["copy"],
        "shift": original.guesses["shift"],
        "base": base,
    }
    direct = list(options(book, query, book.direct(query), extra))
    selected = choices(book, direct)
    applied: dict[str, Witness] = {}
    observed = {signature(book, a) for a in direct}
    offers = {"direct": sorted(observed)}
    for name, best in selected.items():
        if best and not protected and best.route.q > prior:
            endings[name] = best.ending
            applied[name] = describe(best)
        else:
            endings[name] = base
    raw = selected["wide"]
    endings["unguarded"] = raw.ending if raw else base
    if raw:
        applied["unguarded"] = describe(raw)
    if not extra:
        for name, flag in [("common", False), ("mix", True)]:
            offers[name], top, unseen = indirect(book, query, observed, scramble=flag)
            for method, best in [(name, top), (name + "_new", unseen)]:
                if best:
                    applied[method] = describe(best)
                    endings[method] = best.ending
                else:
                    endings[method] = ()
                endings[method + "_fallback"] = (
                    best.ending if best and not protected and not steps else base
                )
    return {
        "given": supplied,
        "endings": endings,
        "applied": applied,
        "offers": offers,
        "protected": protected,
        "prior": str(prior),
    }


def generate(part: str) -> None:
    """Read visible prompts only and record predictions with every competing form."""
    query = list(prompts(part))
    book = Book(t for t, _ in query)
    old = Catalog()
    save = OUT / f"{part}.jsonl"
    with save.open("w", encoding="utf-8") as output:
        for i, (t, more) in enumerate(query):
            base = propose(book, old, t)
            extra = propose(book, old, t, more) if more else None
            if extra:
                extra["reverse"] = propose(book, old, t, more[::-1])["endings"]
            print(
                json.dumps(
                    [base, extra],
                    sort_keys=True,
                    ensure_ascii=False,
                    separators=(",", ":"),
                ),
                file=output,
            )
            if i % 1000 == 0:
                print(i, flush=True)
    print(
        save, digest(save), len(book.all), sum(k == v for k, v in book.mapping.items())
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=["dev", "test"])
    generate(parser.parse_args().part)
