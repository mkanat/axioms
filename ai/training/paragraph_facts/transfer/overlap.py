"""Check complete sentences, continuations and fragments against every training row."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.prepare import DEST
from ai.training.corpus.encyclopedia import tokenize
from ai.training.paragraph_facts.transfer.evaluate import Facts, paired
from ai.training.paragraph_facts.transfer.extend import TARGET

if TYPE_CHECKING:
    from collections.abc import Iterable

    from ai.training.paragraph_facts.transfer.generate import Record

type Tokens = tuple[str, ...]
FIRST = ("was", "born", "in")
LAST = ("died", "in")


class Phrases(NamedTuple):
    """Contiguous sequences taken from one completed sentence."""

    entire: Tokens
    body: Tokens
    continuation: Tokens
    birth: Tokens
    death: Tokens


def phrases(r: Record) -> Phrases:
    """Identify each exact piece without guessing where a name ends."""
    a, b = r.pair
    full = tuple(r.written[TARGET].text.casefold().split())
    body = full[len(tokenize(r.title).split()) :]
    birth = (*FIRST, *a.name(TARGET).casefold().split(), "in", a.year(TARGET))
    death = (*LAST, *b.name(TARGET).casefold().split(), "in", b.year(TARGET))
    if body != (*birth, "and", *death, "."):
        raise ValueError("Sentence no longer uses the discovery frame")
    return Phrases(full, body, body[len(FIRST) :], birth, death)


def find(rows: Iterable[str], queries: set[Tokens]) -> set[Tokens]:
    """Require a contiguous match with no crossing between paragraphs."""
    widths: dict[Tokens, set[tuple[int, int]]] = {FIRST: set(), LAST: set()}
    for q in queries:
        # Any one anchor suffices. It only narrows the exact comparison.
        for marker in (FIRST, LAST):
            start = next(
                (i for i in range(len(q)) if q[i : i + len(marker)] == marker), None
            )
            if start is not None:
                widths[marker].add((start, len(q) - start))
                break
        else:
            raise ValueError("Missing search origin")
    found = set[Tokens]()
    for row in rows:
        text = row.casefold()
        if "was born in" not in text and "died in" not in text:
            continue
        tokens = tuple(text.split())
        for i, word in enumerate(tokens):
            if word not in {"was", "died"}:
                continue
            anchor = FIRST if word == "was" else LAST
            if tokens[i : i + len(anchor)] != anchor:
                continue
            for before, after in widths[anchor]:
                if before <= i and i + after <= len(tokens):
                    phrase = tokens[i - before : i + after]
                    if phrase in queries:
                        found.add(phrase)
    return found


def report() -> None:
    """Weight a repeated fragment once per generated output using it."""
    items = [
        (phrases(r), Facts.proposed(r, TARGET) == labels)
        for r, labels in paired("baseball")
        if r.written[TARGET].complete
    ]
    queries = {phrase for pieces, _ in items for phrase in pieces}
    with (DEST / "train.txt").open(encoding="utf-8") as rows:
        found = find(rows, queries)
    for selected in (False, True):
        counts: Counter[str] = Counter()
        for q, exact in items:
            if selected and not exact:
                continue
            counts["sentences"] += 1
            for label, phrase in zip(q._fields, q, strict=True):
                counts[label] += phrase in found
            counts["both_clauses"] += q.birth in found and q.death in found
        print("exact" if selected else "all", dict(counts))


if __name__ == "__main__":
    report()
