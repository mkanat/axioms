"""Recount tied columns directly on a visible article or control."""

from __future__ import annotations

from collections import Counter
from functools import cached_property
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Sequence

type Words = tuple[int, ...]
EXCHANGES = {
    "J-vote": "J.ballot",
    "J-frame": "J.frame",
    "J-count": "J.count",
    "J-both": "J.both",
    "T-any": "T.any",
    "J-all": "J.all",
    "J-global": "J.global",
    "J-full": "J.full",
}
METHODS = (
    "J.ballot",
    "J.allow",
    "J.first",
    "J.later",
    "E.ballot",
    "P.ballot",
    "S.ballot",
    "U.ballot",
    "J.left",
    "J.right",
    "J.frame",
    "J.loose",
    "J.mass",
    "J.count",
    "E.clue",
    "J.extra",
    "E.frame",
    "P.frame",
    "S.frame",
    "U.frame",
    "E.count",
    "P.count",
    "U.count",
    "T.count",
    "T.any",
    "J.fallback",
    "J.both",
    "E.both",
    "P.both",
    "S.both",
    "U.both",
    "J.any",
    "J.all",
    "J.global",
    "J.full",
    "E.full",
    "P.full",
    "S.full",
    "U.full",
)


class Source:
    """Paragraphs separated by End. No observed Collection can cross End."""

    def __init__(self, raw: Words) -> None:
        """Retain the visible positions without looking up their language."""
        self.raw = raw
        self._known: dict[Words, bool] = {}

    @cached_property
    def positions(self) -> dict[int, list[int]]:
        """Preserve the full set of positions for each visible Mass."""
        groups: dict[int, list[int]] = {}
        for p, x in enumerate(self.raw):
            if x:
                groups.setdefault(x, []).append(p)
        return groups

    def count(self, x: int) -> int:
        """Count real occurrences only."""
        return len(self.positions.get(x, []))

    def seen(self, words: Words) -> bool:
        """Look up the whole proposed Collection in this source."""
        if words not in self._known:
            self._known[words] = any(
                self.raw[p : p + len(words)] == words
                for p in self.positions.get(words[0], [])
            )
        return self._known[words]


class Widths(NamedTuple):
    """Maximal article widths for alternative uses of the current column."""

    frame: int
    answer: int
    left: int
    right: int
    loose: int


class Columns:
    """Search all contiguous subcollections containing a disputed position."""

    def __init__(
        self,
        prefix: Words,
        sources: dict[str, Words],
        letters: Sequence[int],
        counts: Sequence[int],
    ) -> None:
        """E and P may contain internal End markers. P stops at the current cut."""
        self.before = prefix[-5:]
        self.sources = {name: Source(words) for name, words in sources.items()}
        self.sources["J"] = Source((*sources["E"], 0, *sources["P"]))
        self.letters = letters
        self.counts = counts
        self._cache: dict[tuple[str, Words, int], Widths] = {}

    def widths(self, name: str, offer: Words, k: int) -> Widths:
        """Measure the same proposal with several different demands."""
        key = (name, offer, k)
        if key in self._cache:
            return self._cache[key]
        source = self.sources[name]
        frame = answer = left = right = loose = 0
        if source.count(offer[k]):
            whole = self.before + offer
            edge = len(self.before)
            i = edge + k
            for start in range(i + 1):
                for end in range(i + 1, len(whole) + 1):
                    if not whole[end - 1]:
                        break
                    row = whole[start:end]
                    if len(row) < 2 or not any(self.letters[x] for x in row):
                        continue
                    if start >= edge and all(source.count(x) for x in row):
                        loose = max(loose, len(row))
                    if not source.seen(row):
                        continue
                    frame = max(frame, len(row))
                    if start >= edge:
                        answer = max(answer, len(row))
                        if end == i + 1:
                            left = max(left, len(row))
                        if start == i:
                            right = max(right, len(row))
        result = Widths(frame, answer, left, right, loose)
        self._cache[key] = result
        return result

    def evidence(self, name: str, offer: Words, k: int) -> tuple[int, int, int]:
        """Lexicographically compare the article observations in this row."""
        x = offer[k]
        if not x or (name == "J.first" and k) or (name == "J.later" and not k):
            return 0, 0, 0
        frequency = self.counts[x + 1] - self.counts[x]
        if name.startswith("T."):
            return (frequency if name == "T.any" or self.letters[x] else 0), 0, 0
        key, method = name.split(".")
        if method == "any":
            return self.sources[key].count(x), 0, 0
        if method in {"global", "full", "all"}:
            width = self.widths(key, offer, k).frame
            count = self.sources[key].count(x)
            return (
                width,
                (frequency if method == "global" else count),
                (frequency if method == "full" else 0),
            )
        return (*self.article(name, offer, k), 0)

    def article(self, name: str, offer: Words, k: int) -> tuple[int, int]:
        """Look at earlier Masses and neighboring positions in the given source."""
        x = offer[k]
        key, method = name.split(".")
        count = self.sources[key].count(x) if self.letters[x] else 0
        if method == "count":
            return count, 0
        if method == "mass":
            return int(count > 0), 0
        width = self.widths(key, offer, k)
        if method in {"clue", "extra"}:
            later = any(
                self.letters[y]
                and self.counts[y + 1] - self.counts[y] < 4096
                and self.sources["E"].count(y)
                for y in offer[k + 1 :]
            )
            if method == "clue" or not width.answer:
                return int(later), 0
        if method in {"both", "fallback"}:
            return width.frame, count if method == "both" or not width.frame else 0
        if method in {"frame", "loose", "left", "right"}:
            return getattr(width, method), 0
        return width.answer, 0

    def decide(self, name: str, offers: list[Words]) -> int:
        """Return the earliest surviving index in training order."""
        live = list(range(len(offers)))
        for k in range(6):
            masses = Counter(offers[i][k] for i in live)
            first, votes = masses.most_common(1)[0]
            if first or name == "J.allow":
                tied = [i for i in live if masses[offers[i][k]] == votes]
                if len(tied) > votes:
                    evidence = {i: self.evidence(name, offers[i], k) for i in tied}
                    best = max(evidence.values())
                    nominated = Counter(
                        offers[i][k] for i in tied if evidence[i] == best
                    )
                    first = nominated.most_common(1)[0][0]
            live = [i for i in live if offers[i][k] == first]
            if not first or len(live) == 1:
                break
        return live[0]

    def changes(self, offers: list[Words], original: Words) -> dict[str, Words]:
        """Issue changed live replies in the same format as the exchange files."""
        return {
            label: winner
            for label, name in EXCHANGES.items()
            if (winner := offers[self.decide(name, offers)]) != original
        }
