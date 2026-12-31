"""Choose the longer Collection by aligning the preceding positions."""

from __future__ import annotations

import hashlib
from collections import Counter, defaultdict
from itertools import pairwise
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator, Sequence

    from ai.training.initials.expand.context import Example, Prompt

type Column[T] = dict[T, int]
type Votes = dict[str, int]
type Pair = tuple[str, str]
type Offset = tuple[int, str]


def strongest(allowed: int, columns: Iterable[int]) -> tuple[int, int]:
    """Keep every page matching the most columns, adding bit sets in parallel."""
    bits: list[int] = []
    for mask in columns:
        carry = mask & allowed
        j = 0
        while carry:
            if j == len(bits):
                bits.append(carry)
                break
            carry, bits[j] = carry & bits[j], carry ^ bits[j]
            j += 1
    total = 0
    for j in reversed(range(len(bits))):
        considered = allowed & bits[j]
        if considered:
            total += 1 << j
            allowed = considered
    return allowed, total


def local(q: Prompt, *, reverse: bool = False) -> Iterator[Offset]:
    """Retain the eight nearest signed positions in this paragraph."""
    for i, x in enumerate(q.local(8)[:: 1 if reverse else -1], 1):
        yield -i, x
    if q.same < 8:
        yield -q.same - 1, ""


def terms(q: Prompt) -> set[str]:
    """Put each alphanumeric spelling at a single article position."""
    return {w for w in q.before if w.isalnum()}


def adjacent(q: Prompt) -> set[Pair]:
    """Use adjacent alphanumeric words in the article as the unit."""
    return {(x, y) for x, y in pairwise(q.before) if x.isalnum() and y.isalnum()}


def closest(names: Sequence[str], score: Votes) -> str:
    """Use the pre-established training order in case of a tie."""
    return max(names, key=lambda name: score.get(name, 0))


def collect_masks(labels: Sequence[str]) -> Column[str]:
    """Represent the pages attesting each full name by their positions."""
    masks: Column[str] = {}
    for i, full in enumerate(labels):
        masks[full] = masks.get(full, 0) | (1 << i)
    return masks


def shuffled(cases: Sequence[Example]) -> list[str]:
    """Give each page the expansion of the next page in a separate fixed order."""
    order = sorted(
        range(len(cases)),
        key=lambda i: hashlib.sha256(str(cases[i].page).encode()).digest(),
    )
    original = [c.spelling.casefold() for c in cases]
    result = original.copy()
    for i, j in zip(order, order[1:] + order[:1], strict=True):
        result[i] = original[j]
    return result


class Reading(NamedTuple):
    """Keep the decision for each rule and the witnesses for the shared-position rule."""

    choices: dict[str, str]
    pages: int
    fit: int
    also: int
    known: bool
    shared_label: bool


class Origins:
    """Align first occurrences of one uppercase Mass in different articles."""

    def __init__(self, uses: Sequence[Example], queries: Sequence[Prompt]) -> None:
        """Project the positions only onto columns that a visible query needs."""
        self.cases = uses
        labels = [c.spelling.casefold() for c in uses]
        self.represented = collect_masks(labels)
        self.permuted = collect_masks(shuffled(uses))
        self.names = tuple(
            sorted(
                self.represented,
                key=lambda form: (-self.represented[form].bit_count(), form),
            )
        )
        self.counts = Counter(labels)
        self.all = (1 << len(labels)) - 1
        self.components = {w for name in self.names for w in name.split()}
        self.words = {w: 0 for q in queries for w in terms(q)}
        self.pairs = {p: 0 for q in queries for p in adjacent(q)}
        self.signed = {
            c: 0
            for q in queries
            for direction in (False, True)
            for c in local(q, reverse=direction)
        }
        self.near = {w: 0 for q in queries for w in q.local(8)}
        for i, c in enumerate(uses):
            self.add(i, c.prompt)
        self.only = {
            k: found
            for k, v in self.words.items()
            if v.bit_count() >= 2 and (found := self.unanimous(v))
        }

    def add(self, i: int, q: Prompt) -> None:
        """One article can vote just once in each column."""
        mask = 1 << i
        for w in q.before:
            if w in self.words:
                self.words[w] |= mask
        for pair in pairwise(q.before):
            if pair in self.pairs:
                self.pairs[pair] |= mask
        for cell in local(q):
            if cell in self.signed:
                self.signed[cell] |= mask
        for w in q.local(8):
            if w in self.near:
                self.near[w] |= mask

    def unanimous(self, pages: int) -> str:
        """Find columns which have appeared with just one expansion."""
        first = (pages & -pages).bit_length() - 1
        label = self.cases[first].spelling.casefold()
        return label if not (pages & ~self.represented[label]) else ""

    def pick(self, pages: int, *, rotate: bool = False) -> str:
        """Prefer the expansion supported by more of these pages."""
        labels = self.permuted if rotate else self.represented
        return max(self.names, key=lambda name: (pages & labels[name]).bit_count())

    def separate(self, masks: list[int]) -> str:
        """Let different pages support each earlier word of the same expansion."""
        scores = {
            name: sum(bool(v & mask) for v in masks)
            for name, mask in self.represented.items()
        }
        return closest(self.names, scores)

    def known(self, q: Prompt) -> bool:
        """Check for a duplicate final stretch of at least five prior positions."""
        if q.same < 5:
            return False
        positions = self.all
        for n, x in enumerate(reversed(q.local(5)), 1):
            positions &= self.signed[(-n, x)]
        return bool(positions)

    def read(self, q: Prompt) -> Reading:
        """Offer answers from the pictured words, without a withheld target."""
        seen = terms(q)
        words = [self.words[w] for w in seen if self.words[w]]
        offsets = [self.signed[k] for k in local(q)]
        matched, n = strongest(self.all, words)
        both, m = strongest(matched, offsets)
        tied, _ = strongest(self.all, (self.pairs[p] for p in adjacent(q)))
        phrases, _ = strongest(tied, words)
        unique = Counter(self.only[w] for w in seen if w in self.only)
        omitted, _ = strongest(
            self.all, (self.words[w] for w in seen - self.components)
        )
        direct = {k: len(set(k.split()) & seen) for k in self.names}
        choices = {
            "common": self.names[0],
            "literal": closest(self.names, direct),
            "exclusive": closest(self.names, unique),
            "separate": self.separate(words),
            "passage": self.pick(matched),
            "signed": self.pick(strongest(self.all, offsets)[0]),
            "reverse": self.pick(
                strongest(self.all, (self.signed[k] for k in local(q, reverse=True)))[0]
            ),
            "near": self.pick(
                strongest(self.all, (self.near[w] for w in set(q.local(8))))[0]
            ),
            "phrase": self.pick(phrases),
            "align": self.pick(both),
            "rotate": self.pick(both, rotate=True),
            "omit": self.pick(omitted),
        }
        return Reading(choices, both, n, m, self.known(q), bool(seen & self.components))


class Groups:
    """Keep inferred links separate from explicitly paired forms."""

    def __init__(self, rows: Iterable[Example]) -> None:
        """Require independent support for at least two possible readings."""
        first: dict[str, list[Example]] = defaultdict(list)
        self.later: dict[str, list[Example]] = defaultdict(list)
        self.conflicts: dict[str, set[int]] = defaultdict(set)
        for r in rows:
            if r.spelling:
                store = self.later if r.kind == "repeat" else first
                store[r.prompt.short].append(r)
            elif r.kind == "conflict":
                self.conflicts[r.prompt.short].add(r.page)
        self.earlier = {k: group for k, group in first.items() if self.active(group)}

    @staticmethod
    def active(rows: Sequence[Example]) -> bool:
        """Determine ambiguity from training pages, without consulting a question."""
        counts = Counter(r.spelling.casefold() for r in rows)
        return sum(v >= 2 for v in counts.values()) >= 2
