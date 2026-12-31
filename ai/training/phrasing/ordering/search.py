"""Use a learned change of neighbors to find further titles in the corpus."""

from __future__ import annotations

from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.encyclopedia import tokenize
from ai.training.definitions.run import WIDTH
from ai.training.phrasing.ordering.positions import distinctive, origin
from ai.training.phrasing.placements import RADIUS, occurrences, sample

if TYPE_CHECKING:
    from array import array
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.completion.index import Index
    from ai.training.definitions.run import Corpus
    from ai.training.phrasing.evidence import Request
    from ai.training.phrasing.ordering.positions import Origin, Pair

GAP = 5
EARLY = 50
FIRST = 10
type Words = tuple[int, ...]


class Focus(NamedTuple):
    """Use only the prompt and the training articles to find this introduction."""

    title: str
    row: int
    words: Words
    cues: frozenset[int]
    at: Origin


def opening(table: Index, row: int) -> Words:
    """Bound a comparison by both the row end and the opening limit."""
    a, b = table.starts[row : row + 2]
    return tuple(table.text[a : min(a + EARLY, b - 1)])


def span(raw: list[str], title: str) -> tuple[int, int]:
    """Extend an existing heading when a longer capitalized run is visible."""
    words = [w.casefold() for w in raw]
    key = title.split()
    old = next(
        (
            (i, i + len(key))
            for i in range(len(raw))
            if key and words[i : i + len(key)] == key
        ),
        (0, 0),
    )
    options: list[Pair] = [old]
    for i, w in enumerate(raw):
        if not w[0].isupper():
            continue
        j = i + 1
        while j < len(raw) and (raw[j][0].isupper() or raw[j] == "."):
            j += 1
        options.append((i, j))

    def capitals(s: Pair) -> int:
        return sum(w[0].isupper() for w in raw[s[0] : s[1]])

    return max(options, key=capitals)


def focus(book: Corpus, request: Request) -> Focus | None:
    """Check openings containing the visible Masses even when the heading differs."""
    table = book.table
    raw = tokenize(request.prompt).split()
    start, stop = span(raw, request.subject)
    codes = table.encode(raw)
    at = origin(table, codes, start, stop)
    visible = {
        code for code in codes[start:stop] if code > 0 and table.words[code].isalnum()
    }
    if not at or not visible:
        return None
    name = " ".join(raw[start:stop]).casefold()
    other = codes[:start] + codes[stop:]
    cues = {w for w in other if w != at.code and distinctive(table, w)}
    rarest = min(sorted(visible), key=table.frequency)
    rows = {request.row} if request.row >= 0 else set()
    for p in table.witnesses([rarest], 1):
        row = table.row(p)
        if p - table.starts[row] < FIRST and visible.issubset(
            opening(table, row)[:FIRST]
        ):
            rows.add(row)
    if not rows:
        return None

    def rank(row: int) -> tuple[int, ...]:
        words = opening(table, row)
        return (
            bool(cues.intersection(words)),
            row == request.row and name == request.subject,
            book.names[row] == name,
            visible.issubset(words[:FIRST]),
            -sum(words.index(w) if w in words else EARLY for w in visible),
            row,
        )

    row = max(rows, key=rank)
    words = opening(table, row)
    return Focus(name, row, words, frozenset(cues.intersection(words)), at)


def punctuated(path: Path) -> dict[int, str]:
    """Also retain short titles whose only internal punctuation consists of dots."""
    extra = {}
    with path.open(encoding="utf-8") as stream:
        for row, line in enumerate(stream):
            if " . " not in line:
                continue
            label = line.rstrip("\n").casefold().partition(" ( ")[0]
            words = label.split()
            if (
                len(words) <= 2 * WIDTH
                and "." in words
                and all(w == "." or w.isalnum() for w in words)
                and 1 <= len(words) - words.count(".") <= WIDTH
            ):
                extra[row] = label
    return extra


class Site(NamedTuple):
    """A distinctive Mass between one and five places after a chosen origin."""

    word: int
    anchor: int
    position: int
    distance: int
    first: bool
    clear: bool


def sites(table: Index, lead: Words, anchors: Pair) -> Iterator[Site]:
    """Allow inserted symbols and note an intervening occurrence of either origin."""
    for i, x in enumerate(lead):
        if not x or x not in anchors:
            continue
        first = lead.index(x) == i
        clear = True
        for d, w in enumerate(lead[i + 1 : i + 1 + GAP], 1):
            if w in anchors:
                clear = False
            elif distinctive(table, w):
                yield Site(w, x, i, d, first, clear)


class Candidate(NamedTuple):
    """A heading with a prompt cue and at least one shared placement."""

    title: str
    row: int
    words: Words


def search(
    book: Corpus, case: array[int], extra: dict[int, str], source: Focus, anchors: Pair
) -> Iterator[Candidate]:
    """Retrieve in both directions so every comparison sees the same candidates."""
    t = book.table
    if not source.cues:
        return
    seen = {source.row}
    visible = set(source.title.split())
    for w in sorted({s.word for s in sites(t, source.words, anchors)}):
        for p in t.witnesses([w], 1):
            row = t.row(p)
            left = t.starts[row]
            if (
                row in seen
                or p - left >= EARLY
                or not any(x in anchors for x in t.text[max(left, p - GAP) : p])
            ):
                continue
            seen.add(row)
            title = book.names[row] or extra.get(row, "")
            if (
                not title
                or visible.issubset(title.split())
                or set(title.split()) <= visible
            ):
                continue
            lead = opening(t, row)
            if source.cues.isdisjoint(lead):
                continue
            if any(x > 0 and case[x] > 0 for x in t.encode(title.split())):
                yield Candidate(title, row, lead)


def mentioned(table: Index, title: str, options: list[Candidate]) -> set[str]:
    """Mark names within the original radius, allowing uncommon capitalization."""
    by_first: dict[int, dict[Words, str]] = defaultdict(dict)
    for candidate in options:
        ids = tuple(table.encode(candidate.title.split()))
        by_first[ids[0]][ids] = candidate.title
    found = set()
    size = len(title.split())
    for p in sample(list(occurrences(table, title))):
        a, b = table.starts[table.row(p) : table.row(p) + 2]
        for i in range(max(a, p - RADIUS), min(b - 1, p + size + RADIUS)):
            if p <= i < p + size or table.text[i] not in by_first:
                continue
            for ids, label in by_first[table.text[i]].items():
                if i < p < i + len(ids):
                    continue
                if tuple(table.text[i : i + len(ids)]) == ids:
                    found.add(label)
    return found
