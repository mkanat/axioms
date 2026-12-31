"""Use other titles at the same position to compare two offered headings."""

from __future__ import annotations

from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.phrasing.descriptions.align import MIN_HEADINGS, collect, proposed
from ai.training.phrasing.evidence import EARLY
from ai.training.phrasing.placements import similar

if TYPE_CHECKING:
    from array import array
    from collections.abc import Sequence

    from ai.training.definitions.run import Corpus
    from ai.training.phrasing.contrasts.position import Phrase
    from ai.training.phrasing.descriptions.align import Word

TOP = 10


class Request(NamedTuple):
    """One visible phrase with two alternatives, always in alphabetical order."""

    phrase: Phrase
    names: tuple[str, str]


class Learned(NamedTuple):
    """Disjoint examples and descriptions for the offered alternatives."""

    question: Request
    count: int
    reverse_count: int
    ranked: list[str]
    frequent: list[str]
    before: list[str]


def filter_words(words: list[str], options: list[Word], request: Request) -> list[str]:
    """Exclude spelling matches in the prompt and either offered name."""
    banned = [words[x] for x in request.phrase]
    for name in request.names:
        banned.extend(name.split())
    return [
        words[w.code]
        for w in options[:TOP]
        if not any(similar(words[w.code], b) for b in banned)
    ]


def describe(
    book: Corpus, case: array[int], request: Request, blocked: set[str], *, before: bool
) -> tuple[int, list[str], list[str]]:
    """Use neither a target heading nor any of its own rows as a donor."""
    donors = collect(book, case, request.phrase, before=before)
    distinct = {
        d.title: d.opening
        for d in donors
        if d.title not in blocked and book.names[d.row] not in blocked
    }
    n = len(distinct)
    if n < MIN_HEADINGS:
        return n, [], []
    a, b = proposed(book, distinct)
    return (
        n,
        filter_words(book.table.words, a, request),
        filter_words(book.table.words, b, request),
    )


def infer(
    book: Corpus, case: array[int], request: Request, blocked: set[str]
) -> Learned:
    """Compare the same spelling at the positions just after and just before."""
    n, after, common = describe(book, case, request, blocked, before=False)
    m, before, _ = describe(book, case, request, blocked, before=True)
    return Learned(request, n, m, after, common, before)


def rotated(observations: Sequence[Learned]) -> list[list[str]]:
    """Give each prompt a different description list of exactly the same length."""
    groups: dict[int, list[int]] = defaultdict(list)
    for i, o in enumerate(observations):
        groups[len(o.ranked)].append(i)
    replacement = [[] for _ in observations]
    for group in groups.values():
        for j, i in enumerate(group):
            position = group[(j + len(group) // 2) % len(group)]
            replacement[i] = observations[position].ranked
    return replacement


def occurs(tokens: list[str], proposed_words: list[str]) -> int:
    """Each suggested spelling present contributes one independent of repetitions."""
    return len(set(tokens).intersection(proposed_words))


def score(
    words: list[str], item: Learned, moved: list[str], text: list[str]
) -> dict[str, int]:
    """Test exact descriptive Masses against each other and spelling controls."""
    start = text[:EARLY]
    later = text[EARLY : 2 * EARLY]
    center = words[item.question.phrase[1]]
    k = min(len(item.ranked), len(item.before))
    visible = int(any(similar(center, w) for w in start))
    inferred = occurs(start, item.ranked)
    return {
        "inferred": inferred,
        "one": occurs(start, item.ranked[:1]),
        "visible": visible,
        "add": visible + inferred,
        "frequent": occurs(start, item.frequent),
        "before": occurs(start, item.before),
        "matched_after": occurs(start, item.ranked[:k]),
        "matched_before": occurs(start, item.before[:k]),
        "rotated": occurs(start, moved),
        "later": occurs(later, item.ranked),
    }


def compare(
    book: Corpus, item: Learned, moved: list[str], widespread: set[str]
) -> dict[str, int]:
    """Keep the signed preference. Zero indicates that neither option won."""
    a, b = item.question.names
    opening = [
        [book.table.words[x] for x in book.text(book.pages[name])[: 2 * EARLY]]
        for name in (a, b)
    ]
    first, second = (score(book.table.words, item, moved, text) for text in opening)
    fewer = [x for x in item.ranked if x not in widespread]
    return {
        "full": int(all(len(text) == 2 * EARLY for text in opening)),
        "matched": min(len(item.ranked), len(item.before)),
        **{k: first[k] - second[k] for k in first},
        "less_common": occurs(opening[0][:EARLY], fewer)
        - occurs(opening[1][:EARLY], fewer),
    }
