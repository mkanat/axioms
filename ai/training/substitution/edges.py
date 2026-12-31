"""Recheck unseen positions literally and ask about each edge on its own."""

from __future__ import annotations

import csv
from typing import TYPE_CHECKING

from ai.training.substitution.audit import credit, read_ratings
from ai.training.substitution.expand import other_rows
from ai.training.substitution.families import observe
from ai.training.substitution.run import OUTPUT, Request, key, paragraphs

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.substitution.families import Frames

type Cases = list[tuple[Request, str, str]]


def table(name: str) -> Iterator[dict[str, str]]:
    """Read space-tokenized text with literal quotation marks."""
    with (OUTPUT / f"{name}.tsv").open(encoding="utf-8") as stream:
        yield from csv.DictReader(stream, delimiter="\t", quoting=csv.QUOTE_NONE)


def cases(name: str, controls: dict[str, str]) -> Cases:
    """Identify the marked word and both proposed changes."""
    result = []
    for row in table(name):
        words = row["marked"].split()
        (i,) = (
            j
            for j, w in enumerate(words)
            if w[0] == "[" and w[-1] == "]" and w[1:-1].isalpha()
        )
        words[i] = words[i][1:-1]
        result.append((Request(tuple(words), i), row["choice"], controls[words[i]]))
    return result


def familiar(slot: tuple[str, str], positions: set[tuple[str, str]]) -> int:
    """Count exterior origins observed in the required direction."""
    left, right = slot
    return int(any(a == left for a, _ in positions)) + int(
        any(b == right for _, b in positions)
    )


def score(name: str, changes: Cases, wiki: Frames, other: Frames) -> None:
    """Reject an observed slot, then score preferred choices by signed evidence."""
    ids = {key(q, y) for q, y, _ in changes}
    if name == "expand":
        ids.update(key(q, c) for q, _, c in changes)
    ratings = read_ratings(f"{name}_ratings.tsv", ids)
    buckets: list[list[str]] = [[], [], []]
    for query, choice, control in changes:
        slot = query.slot()
        for word in {query.source(), choice, control}:
            if slot in wiki[word] or slot in other[word]:
                raise ValueError(f"Training witness for {word} at {slot}")
        buckets[familiar(slot, wiki[choice])].append(ratings[key(query, choice)])
    print(name, "familiar edges, count, grammar, coherence, gist")
    for n, votes in enumerate(buckets):
        print(n, len(votes), *credit(votes))


def main() -> None:
    """Rebuild position sets from full tokens instead of packed indices."""
    controls = {r["word"]: r["control"] for r in table("proposals")}
    panels = {name: cases(name, controls) for name in ("expand", "matched")}
    rows = [row for group in panels.values() for row in group]
    words = {q.source() for q, _, _ in rows}
    if len(words) != len(rows) or len({q.words for q, _, _ in rows}) != len(rows):
        raise ValueError("Repeated source word or sentence")
    phrases = {p for _, a, b in rows for p in (a, b)}
    wiki, _ = observe(paragraphs(), words, phrases)
    other, _ = observe(other_rows("train"), words, phrases)
    for name, changes in panels.items():
        score(name, changes, wiki, other)
    print(
        len(words),
        "source words,",
        sum(len({a, b}) for _, a, b in rows),
        "distinct substitutions checked",
    )


if __name__ == "__main__":
    main()
