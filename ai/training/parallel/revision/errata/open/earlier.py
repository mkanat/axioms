"""Follow up on visible evidence inside the current paragraph and nearby notices."""

from __future__ import annotations

import argparse
from itertools import groupby
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.pg19 import DEST
from ai.training.parallel.revision.errata.collect import MARKS
from ai.training.parallel.revision.errata.open.letters import Inventory, align
from ai.training.parallel.revision.errata.open.run import results
from ai.training.parallel.revision.errata.open.streams import cuts
from ai.training.parallel.revision.errata.open.writer import advance

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

    from ai.training.parallel.align import Row
    from ai.training.parallel.revision.errata.open.run import Result
    from ai.training.parallel.revision.errata.open.streams import Cut
    from ai.training.parallel.revision.errata.open.writer import Query


def short(word: str, close: str) -> Row:
    """Predict one word and a closing mark, or abstain."""
    return (word, close) if word else ()


def quoted(tail: Row, close: str) -> Row:
    """Retain punctuation in an observed short quotation."""
    if not tail or not tail[0].isalpha():
        return ()
    for j in range(1, min(len(tail), 4)):
        if tail[j] in MARKS:
            return tail[: j + 1]
        if any(w.isalnum() for w in tail[j]):
            break
    return short(tail[0], close)


def nearest(left: Row, close: str) -> dict[str, Row]:
    """Try both the preceding quote and the full prefix at the same spelling cost."""
    x = left[-1]
    text = left[:-1]
    edges = [i for i, w in enumerate(text) if w in MARKS]
    excerpt = text[edges[-2] + 1 : edges[-1]] if len(edges) >= 2 else ()
    proposals = {}
    for label, words in (("paragraph", text), ("excerpt", excerpt)):
        choices = [
            (cell.width(), -i, w)
            for i, w in enumerate(words)
            if w.isalpha() and (cell := align(x, w))
        ]
        proposals[label] = short(min(choices)[2], close) if choices else ()
    return proposals


def observed(past: list[bytes], prefix: Row, old: Cut | None) -> Row:
    """If a past opening is in the same paragraph, slice only what is visible."""
    if old is None:
        return ()
    row = prefix if old.row == len(past) else tuple(past[old.row].decode().split())
    return quoted(row[old.stop : old.stop + 4], old.close)


class Local:
    """Keep only positions and Masses that were already known at earlier cuts."""

    def __init__(self) -> None:
        """Initialize fresh positions for a new book."""
        self.last: dict[Query, Cut] = {}
        self.exact: dict[tuple[Query, str], Cut] = {}
        self.earlier: dict[tuple[Query, str], Cut] = {}

    def proposals(
        self, c: Cut, past: list[bytes], prefix: Row, body: bytearray
    ) -> dict[str, Row]:
        """Generate all interventions before comparing with the frozen guesses."""
        phrase = c.bridge, c.quote
        key = phrase, c.word
        last = self.last.get(phrase)
        match = self.exact.get(key)
        if match and match.row < c.row:
            self.earlier[key] = match
        prior = observed(past, prefix, last)
        exact = observed(past, prefix, match)
        same_row = exact if match and match.row == c.row else ()
        copy = same = placed = ()
        if last and prior and last.word == prior[0]:
            copy = (c.word, *prior[1:])
            if len(copy) > 2:
                same = copy
                if b" " + " ".join(same[:-1]).encode() + b" " in body:
                    placed = same
        self.last[phrase] = self.exact[key] = c
        start = c.stop - 4 - len(c.bridge)
        return {
            **nearest((*prefix[:start], c.word), c.close),
            "last": prior,
            "exact": exact,
            "earlier": observed(past, prefix, self.earlier.get(key)),
            "same_row": same_row,
            "copy": copy,
            "marks": same,
            "placed": placed,
            "combined": exact or placed,
        }


class Event(NamedTuple):
    """Compare the new alternatives to the original, fixed answers."""

    case: Result
    joint: Row
    learned: Row
    proposals: dict[str, Row]

    def score(self, choice: Row) -> int:
        """Give two for finishing the quote, one for just the word and zero otherwise."""
        if not choice or self.case.target != choice[0]:
            return 0
        return 1 + int(list(choice) == self.case.suffix[: len(choice)])


def follow(split: str) -> Iterator[Event]:
    """Use only the matching prefix and completed earlier paragraphs."""
    blank = Inventory({})
    for name, cases in groupby(
        (q for q in results(split) if q.scope), key=lambda q: q.name
    ):
        words = {(q.row, q.stop): q for q in cases}
        lines = (DEST / "parts" / name).read_bytes().splitlines()
        events = [c for c in cuts(lines) if (c.row, c.stop) in words]
        if len(events) != len(words):
            raise ValueError(f"Openings changed in {name}")
        memory = Local()
        past: list[bytes] = []
        for c, book in advance(lines, events, blank):
            past.extend(lines[len(past) : c.row])
            visible = tuple(lines[c.row].decode().split()[: c.stop])
            answers = memory.proposals(c, past, visible, book.text)
            q = words[(c.row, c.stop)]
            yield Event(
                q,
                short(q.answers["joint"], c.close),
                short(q.answers["learned"], c.close),
                answers,
            )


def score(rows: Sequence[Event], base: str, *, examples: bool) -> None:
    """Compare on all cases and separately on the openings that could change."""
    if not rows:
        return
    references = [e.score(e.joint if base == "joint" else e.learned) for e in rows]
    print(
        len(rows),
        "books",
        len({e.case.name for e in rows}),
        "control",
        base,
        "word",
        sum(n > 0 for n in references),
        "quote",
        references.count(2),
    )
    for name in rows[0].proposals:
        cases = [
            (e, n) for e, n in zip(rows, references, strict=True) if e.proposals[name]
        ]
        outcomes = [e.score(e.proposals[name]) for e, _ in cases]
        old = [n for _, n in cases]
        print(
            name,
            len(cases),
            "books",
            len({e.case.name for e, _ in cases}),
            "words",
            sum(n > 0 for n in old),
            sum(n > 0 for n in outcomes),
            "quotes",
            old.count(2),
            outcomes.count(2),
            "wins",
            sum(n == 0 and m > 0 for n, m in zip(old, outcomes, strict=True)),
            "losses",
            sum(n > 0 and m == 0 for n, m in zip(old, outcomes, strict=True)),
        )
        if examples:
            for e, n in cases:
                q = e.case
                if n != e.score(e.proposals[name]):
                    print(
                        q.name,
                        q.row,
                        q.stop,
                        q.x,
                        q.bridge,
                        e.joint,
                        e.proposals[name],
                        q.suffix[:4],
                    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("splits", nargs="+", choices=("check", "dev", "test"))
    parser.add_argument("--examples", action="store_true")
    args = parser.parse_args()
    for part in args.splits:
        trial = list(follow(part))
        print(part, "main")
        score(trial, "joint", examples=args.examples)
        score(trial, "learned", examples=False)
        print(part, "first-side")
        score([e for e in trial if e.case.scope == 1], "joint", examples=False)
