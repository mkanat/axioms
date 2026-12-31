"""Complete the last row of a prompt by aligning it with earlier rows."""

from __future__ import annotations

import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import cache, lru_cache
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

type Row = tuple[str, ...]
type Span = tuple[Row, Row]
type Positions = tuple[tuple[int, int], ...]


def tokenize(text: str) -> Row:
    """Use exact written Masses and keep punctuation."""
    return tuple(re.findall(r"\w+|[^\w\s]", text))


@cache
def end_masses(path: Path) -> set[str]:
    """Frequent Brown Masses that often occupy position -1 relative to End."""
    counts: Counter[str] = Counter()
    ends: Counter[str] = Counter()
    with path.open(encoding="utf-8") as lines:
        for line in lines:
            tokens = line.split()
            counts.update(tokens)
            ends.update(tokens[-1:])
    return {word for word, n in ends.items() if n >= 100 and 3 * n >= counts[word]}


def split_rows(words: Row, ends: set[str]) -> tuple[list[Row], Row]:
    """Preserve each observed terminal Mass at the end of its row."""
    rows: list[Row] = []
    start = 0
    for pos, word in enumerate(words, 1):
        if word in ends:
            rows.append(words[start:pos])
            start = pos
    return rows, words[start:]


def parse(text: str, train: Path) -> tuple[list[Row], Row]:
    """Use explicit row breaks when available. Otherwise infer them."""
    if "|" in text:
        *history, prefix = map(tokenize, text.split("|"))
        return history, prefix
    words = tokenize(text)
    rows, prefix = split_rows(words, end_masses(train))
    if rows:
        return rows, prefix

    # A repeated unfamiliar separator works if two preceding rows independently
    # align with the final prefix at identical displacements.
    options: dict[str, int] = {}
    for token, n in Counter(words).items():
        if n < 2:
            continue
        past, final = split_rows(words, {token})
        support = Counter(
            i
            for row in past
            for i, (a, b) in enumerate(zip(row[:-1], final, strict=False))
            if a == b
        )
        count = sum(value >= 2 for value in support.values())
        if count:
            options[token] = count
    best_score = max(options.values(), default=0)
    leaders = {token for token, n in options.items() if n == best_score}
    return split_rows(words, leaders) if len(leaders) == 1 else ([], words)


@lru_cache(maxsize=2048)
def anchors(old: Row, new: Row) -> Positions:
    """Match as many identical Masses as possible without crossing."""
    previous: list[Positions] = [()] * (len(new) + 1)
    for i, x in enumerate(old):
        current: list[Positions] = [()]
        for j, y in enumerate(new):
            if x == y:
                current.append((*previous[j], (i, j)))
            else:
                current.append(max(previous[j + 1], current[-1], key=len))
        previous = current
    return previous[-1]


def intervals(old: Row, new: Row, matches: Positions) -> Iterator[Span]:
    """Pair nonempty intervals between neighboring aligned origins."""
    a = b = 0
    for i, j in (*matches, (len(old), len(new))):
        if i > a and j > b:
            yield old[a:i], new[b:j]
        a, b = i + 1, j + 1


def projection(changes: set[Span], rows: list[Row]) -> set[Span]:
    """Transfer a second changed interval witnessed in another pair of rows."""
    inferred: set[Span] = set()
    for a, b in changes:
        for old in rows:
            if a[0] not in old:
                continue
            for new in rows:
                if b[0] not in new or old == new:
                    continue
                paired = set(intervals(old, new, anchors(old, new)))
                if (a, b) in paired:
                    inferred.update(paired - changes)
    return inferred


def replace(row: Row, changes: set[Span]) -> Row:
    """Use each change at most once per position. Leave conflicts alone."""
    alternatives: dict[Row, set[Row]] = defaultdict(set)
    for old, new in changes:
        alternatives[old].add(new)
    out: list[str] = []
    i = 0
    while i < len(row):
        pieces = [part for part in alternatives if row[i : i + len(part)] == part]
        if pieces and len(alternatives[part := max(pieces, key=len)]) == 1:
            out.extend(next(iter(alternatives[part])))
            i += len(part)
        else:
            out.append(row[i])
            i += 1
    return tuple(out)


@dataclass(frozen=True)
class Match:
    """One possible alignment of a prior row with the observed prefix."""

    index: int
    cut: int
    positions: Positions
    overlap: int
    last: bool
    signed: int
    difference: int


def candidates(history: list[Row], prefix: Row) -> Iterator[Match]:
    """Align on Start or the last visible Mass."""
    if not prefix:
        return
    found = False
    bag = Counter(prefix)
    for index, row in enumerate(history):
        for cut, word in enumerate(row, 1):
            last = word == prefix[-1]
            if cut != len(prefix) and not last:
                continue
            seen = row[:cut]
            overlap = (Counter(seen) & bag).total()
            if overlap:
                found = True
                signed = sum(
                    a == b
                    for a, b in zip(reversed(seen), reversed(prefix), strict=False)
                )
                yield Match(
                    index,
                    cut,
                    anchors(seen, prefix),
                    overlap,
                    last,
                    signed,
                    abs(cut - len(prefix)),
                )
    if not found:
        # Even an unseen first Mass can inherit a unanimous observation at +2.
        cut = len(prefix)
        available = [i for i, row in enumerate(history) if len(row) > cut]
        if len(available) > 1 and len({history[i][cut] for i in available}) == 1:
            for index in available:
                yield Match(index, cut, (), 0, last=False, signed=0, difference=0)


def winners(rows: list[Row]) -> list[Row]:
    """Each aligned occurrence votes once for a whole continuation."""
    counts = Counter(rows)
    top = max(counts.values(), default=0)
    return [row for row, n in counts.items() if n == top]


def best(matches: list[Match], *, ordered: bool) -> list[Match]:
    """Prefer a matching last Mass, then joint evidence, then similar widths."""

    def rank(m: Match) -> tuple[int, ...]:
        if ordered:
            return (m.last, m.signed, len(m.positions), -m.difference)
        return (m.last, m.overlap, -m.difference)

    high = max(map(rank, matches), default=())
    return [m for m in matches if rank(m) == high]


def complete(history: list[Row], prefix: Row) -> tuple[int, int, dict[str, list[Row]]]:
    """Construct whole continuations without looking at the target row's End."""
    matches = list(candidates(history, prefix))
    groups: dict[str, list[Row]] = {
        "mass": [history[m.index][m.cut :] for m in matches if m.last],
        "bag": [history[m.index][m.cut :] for m in best(matches, ordered=False)],
        "order": [],
        "reuse": [],
        "pair": [],
    }
    support = 0
    for m in best(matches, ordered=True):
        support = m.signed if m.last else 0
        old = history[m.index]
        row = old[m.cut :]
        changes = set(intervals(old[: m.cut], prefix, m.positions))
        groups["order"].append(row)
        groups["reuse"].append(replace(row, changes))
        extra = projection(changes, history[: m.index] + history[m.index + 1 :])
        groups["pair"].append(replace(row, changes | extra))
    unordered = max((m.overlap for m in matches if m.last), default=0)
    return support, unordered, {name: winners(rows) for name, rows in groups.items()}


def _copies(old: Row, prefix: Row) -> Iterator[Row]:
    """Project A X B X D onto A Y B followed by a possibly partial Y."""
    for i in range(min(len(old), len(prefix))):
        if old[:i] != prefix[:i]:
            break
        for j in range(i + 2, len(old)):
            for width in range(1, min(j - i - 1, len(old) - j) + 1):
                if old[i + width - 1] != old[j + width - 1]:
                    break
                bridge = old[i + width : j]
                for end in range(i + 1, len(prefix) - len(bridge) + 1):
                    if prefix[end : end + len(bridge)] != bridge:
                        continue
                    replacement = prefix[i:end]
                    exposed = prefix[end + len(bridge) :]
                    if replacement[: len(exposed)] == exposed:
                        yield replacement[len(exposed) :] + old[j + width :]


def whole(history: list[Row], prefix: Row, fallback: list[Row]) -> list[Row]:
    """Require a unique answer shared by every row admitting a decomposition."""
    sets = [found for row in history if (found := set(_copies(row, prefix)))]
    common = set.intersection(*sets) if sets else set()
    return list(common) if len(common) == 1 else fallback


def _letters(source: str, target: str, query: str) -> set[str]:
    """Look inside each Mass for a repeated interval, from both boundaries."""
    # No letter can equal this separator.
    forward = _copies((*source, "", *target), (*query, ""))
    backward = _copies((*source[::-1], "", *target[::-1]), (*query[::-1], ""))
    return {"".join(row) for row in forward} | {
        "".join(reversed(row)) for row in backward
    }


def spell(
    history: list[Row], prefix: Row, fallback: list[Row], *, rotate: bool = False
) -> list[Row]:
    """Reapply Collection alignment to the letters of a varying column."""
    width = len(prefix)
    if (
        len(history) < 2
        or len({len(r) for r in history}) != 1
        or len(history[0]) <= width
    ):
        return fallback
    varying = [i for i in range(width) if any(row[i] != prefix[i] for row in history)]
    if len(varying) != 1:
        return fallback
    index = varying[0]
    sources = [row[index] for row in history]
    if len(set(sources)) < 2:
        return fallback
    if rotate:
        sources = sources[1:] + sources[:1]
    answer: list[str] = []
    for column in zip(*(row[width:] for row in history), strict=True):
        if len(set(column)) == 1:
            answer.append(column[0])
            continue
        votes = [
            _letters(x, z, prefix[index]) for x, z in zip(sources, column, strict=True)
        ]
        common = set.intersection(*votes)
        if len(common) != 1:
            return fallback
        answer.append(next(iter(common)))
    return [tuple(answer)]
