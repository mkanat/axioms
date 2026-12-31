"""Continue with an observed Collection or by changing the origin again."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING

from ai.training.bridges.further.joint.align import DIR, MAINS, load
from ai.training.bridges.further.joint.continuation import release
from ai.training.bridges.further.joint.propose import trials
from ai.training.bridges.further.joint.results import matched
from ai.training.bridges.further.prepare import stops
from ai.training.bridges.tables import PG, Books, Cells
from ai.training.completion.index import Index

if TYPE_CHECKING:
    from ai.training.bridges.further.joint.propose import Trial
    from ai.training.bridges.propose import Offer

type Words = tuple[str, ...]
type Choices = dict[str, tuple[Offer, Offer]]


def collection(t: Index, r: Offer) -> Words:
    """Start with the proposed word in its first observed D row."""
    words: list[str] = []
    for w in t.text[r.first + 1 : r.first + 6]:
        if not w:
            break
        words.append(t.words[w])
    if not words or words[0] != r.word:
        raise ValueError("Incorrect position witness")
    return tuple(words)


def continue_from(eligible: Choices, x: str, i: int) -> Words:
    """Stop at a missing or repeated origin."""
    seen = set()
    words: list[str] = []
    while x in eligible and x not in seen and len(words) < 5:
        seen.add(x)
        x = eligible[x][i].word
        words.append(x)
    return tuple(words)


def hits(t: Index, start: int, x: str, words: Words) -> list[int]:
    """Count the length of exact continuation at every actual first-word match."""
    result = []
    codes = t.encode(words)
    for end in t.witnesses([t.ids[x], codes[0]], 2):
        if end < start:
            raise ValueError("The first proposed word was already present")
        size = 0
        for observed, requested in zip(
            t.text[end : end + len(words)], codes, strict=False
        ):
            if observed != requested:
                break
            size += 1
        result.append(size)
    return result


def count(
    rows: Counter[str], i: int, attempts: int, matches: int, *, both: bool
) -> None:
    """Keep single paths separate from comparable ones."""
    for label in ("all", "paired") if both else ("all",):
        prefix = f"{label}_{i}"
        rows[f"{prefix}_anchors"] += 1
        rows[f"{prefix}_positions"] += attempts
        rows[f"{prefix}_hits"] += matches


def report(name: str, t: Index, e: Cells, start: int, tests: list[Trial]) -> None:
    """Report coverage and actual later text separately by length and path."""
    eligible = {
        r.case.words[0]: pair for r in tests if (pair := next(matched(r, 1), None))
    }
    for rule in ("collection", "change"):
        results = {k: Counter[str]() for k in (1, 2, 3, 5)}
        for j, (x, pair) in enumerate(eligible.items()):
            if j % 64 == 0:
                release(t)
            candidates = [
                collection(t, r)
                if rule == "collection"
                else continue_from(eligible, x, i)
                for i, r in enumerate(pair)
            ]
            for i, choice in enumerate(candidates):
                matching = hits(t, start, x, choice)
                if max(matching, default=0) >= 3:
                    print(name, rule, i, x, choice, max(matching))
                for k, values in results.items():
                    if len(choice) >= k:
                        count(
                            values,
                            i,
                            e.totals[x],
                            sum(q >= k for q in matching),
                            both=len(candidates[1 - i]) >= k,
                        )
        for k, values in results.items():
            print(name, rule, k, dict(values))


if __name__ == "__main__":
    table = Index(PG / "index")
    books = Books.find(table)
    boundary = books.starts[stops(table, books)[100]]
    frequencies = Cells(DIR, "e100", table)
    data = trials()
    for panel in MAINS:
        report(panel, table, frequencies, boundary, [data[g] for g in load(panel)])
