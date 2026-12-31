"""Score the whole exchanged reply and the first two positions against direct writing."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

from ai.training.alternates.common import DATA
from ai.training.alternates.reversal.choices import answers, groups, ordinary
from ai.training.alternates.reversal.prepare import ROOT
from ai.training.alternates.terms import registry, strict

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.alternates.reversal.choices import Answer
    from ai.training.alternates.terms import Term


class Result(NamedTuple):
    """Score visible-prefix predictions against the first hidden symbols."""

    first: bool
    pair: bool
    full: bool
    direct: bool
    first_direct: bool
    pair_direct: bool
    swap: bool
    full_swap: bool
    possible: bool


def evaluate(
    a: Answer,
    forms: list[Term],
    names: dict[int, str],
    lookup: dict[str, int],
    text: str,
) -> Result:
    """Require the closer in a full reply. Score End at most once."""
    hidden = [*text.split(), ""]
    body = [*forms[a.y].text.split(), ")"]
    direct = a.direct
    available = bool(direct.count)
    first = available and names[direct.first] == hidden[0]
    pair = first and (not direct.first or names[direct.second] == hidden[1])
    swapped = False
    if a.swap >= 0:
        other = [*forms[a.swap].text.split(), ")"]
        swapped = other == hidden[: len(other)]
    z = -1
    if ")" in hidden:
        z = lookup.get(" ".join(hidden[: hidden.index(")")]), -1)
    legal = z >= 0 and ordinary(forms[z]) and strict(forms[a.x], forms[z])
    return Result(
        body[0] == hidden[0],
        body[:2] == hidden[:2],
        body == hidden[: len(body)],
        available,
        first,
        pair,
        a.swap >= 0,
        swapped,
        legal,
    )


@dataclass
class Score:
    """Keep signed gains and losses, along with concentration by spelling."""

    n: int = 0
    counts: list[int] = field(default_factory=lambda: [0] * len(Result._fields))
    gain: int = 0
    loss: int = 0
    correct: Counter[int] = field(default_factory=Counter)
    pages: set[int] = field(default_factory=set)
    terms: set[int] = field(default_factory=set)

    def observe(self, x: int, page: int, v: Result) -> None:
        """Give no point for a missing literal answer."""
        self.n += 1
        self.terms.add(x)
        for i, value in enumerate(v):
            self.counts[i] += value
        self.gain += v.pair and not v.pair_direct
        self.loss += v.pair_direct and not v.pair
        if v.full:
            self.correct[x] += 1
            self.pages.add(page)

    def report(self) -> tuple[int, ...]:
        """Summarize the predeclared comparison without tuning the offers."""
        return (
            self.n,
            len(self.terms),
            *self.counts,
            self.gain,
            self.loss,
            len(self.correct),
            len(self.pages),
            max(self.correct.values(), default=0),
        )


def names_for(offers: dict[int, Answer]) -> dict[int, str]:
    """Read only the spellings called for by the literal control."""
    needed = {
        word for a in offers.values() for word in (a.direct.first, a.direct.second)
    }
    with (DATA / "words").open(encoding="utf-8") as f:
        names = {i: w.rstrip("\n") for i, w in enumerate(f) if i in needed}
    if names.get(0) != "" or len(names) != len(needed):
        raise ValueError("Missing literal words")
    return names


def partitions(x: int, seen: set[int]) -> Iterator[str]:
    """Keep the earliest fresh opening per spelling in corpus order."""
    yield "uses"
    if x not in seen:
        seen.add(x)
        yield "first"


class Trace(NamedTuple):
    """A fresh opening and its observed following positions."""

    row: int
    page: int
    mark: int
    x: int
    prior: int
    text: str


def traces() -> Iterator[Trace]:
    """Recover each held-out location, even if no token followed the mark."""
    with (ROOT / "uses").open(encoding="utf-8") as f:
        for line in f:
            row, page, mark, x, prior, text = line.rstrip("\n").split(" ", 5)
            yield Trace(int(row), int(page), int(mark), int(x), int(prior), text)


def run() -> None:
    """Answers are fixed before evaluation, including matched partner identities."""
    offers = answers()
    forms = registry()
    names = names_for(offers)
    lookup = {term.text: i for i, term in enumerate(forms)}
    labels = {x: list(groups(a, forms)) for x, a in offers.items()}
    seen: set[int] = set()
    totals: dict[tuple[str, str], Score] = defaultdict(Score)
    with (ROOT / "hits").open("w", encoding="utf-8") as out:
        for r in traces():
            x = r.x
            a = offers[x]
            v = evaluate(a, forms, names, lookup, r.text)
            tags = labels[x]
            if "ordinary" in tags and not r.prior:
                tags = [*tags, "unmentioned"]
            for scope in partitions(x, seen):
                for k in tags:
                    totals[(scope, k)].observe(x, r.page, v)
                if v.full:
                    print(
                        scope,
                        x,
                        a.y,
                        a.support,
                        a.direct.any_opening,
                        r.row,
                        r.page,
                        r.mark,
                        forms[x].text,
                        forms[a.y].text,
                        ",".join(tags),
                        sep="\t",
                        file=out,
                    )
    print(
        "scope group n spellings",
        *Result._fields,
        "gain loss correct_spellings correct_pages most",
    )
    for k, c in sorted(totals.items()):
        print(*k, *c.report())


if __name__ == "__main__":
    argparse.ArgumentParser(description=__doc__).parse_args()
    run()
