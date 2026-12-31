"""Compare ordered utterances by the observed positions of their differing Masses."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from fractions import Fraction
from itertools import groupby
from typing import TYPE_CHECKING

from ai.training.linked.questions import residue

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable, Iterator, Sequence

    from ai.training.linked.questions import Words

# Keep two 24-bit origin numbers in one integer. Start and End have separate IDs.
SHIFT = 24
LIMIT = 1 << SHIFT
START = 1
END = 2
NARROW = 32
ZERO = Fraction(0)


def frame(left: int, right: int) -> int:
    """Represent one ordered pair of Masses."""
    return (left << SHIFT) + right


def split(key: int) -> tuple[int, int]:
    """Restore the two origins for inspection."""
    return key >> SHIFT, key & (LIMIT - 1)


def intervals(words: Words, other: Words) -> tuple[Words, ...]:
    """Keep each unbroken run of changed words as a single Collection."""
    return tuple(
        tuple(g)
        for absent, g in groupby(words, lambda x: x not in other and x[0].isalnum())
        if absent
    )


def fraction(shared: int, total: int) -> Fraction:
    """Use zero when neither Mass gives any evidence."""
    return Fraction(shared, total) if shared else ZERO


def overlap(a: set[int], b: set[int]) -> Fraction:
    """Count shared positions once, regardless of repetition."""
    k = len(a & b)
    return fraction(k, len(a) + len(b) - k)


def align[T](
    a: Sequence[T], b: Sequence[T], match: Callable[[T, T], Fraction]
) -> Fraction:
    """Return the largest sum over all noncrossing one-to-one alignments."""
    prev = [ZERO] * (len(b) + 1)
    for x in a:
        row = [ZERO]
        for j, y in enumerate(b):
            row.append(max(row[j], prev[j + 1], prev[j] + match(x, y)))
        prev = row
    return prev[-1]


def spelling(a: Words, b: Words) -> Fraction:
    """Align each residual letter string without distinguishing word boundaries."""
    x, y = "".join(a), "".join(b)
    prev = [0] * (len(y) + 1)
    for letter in x:
        row = [0]
        for j, other in enumerate(y):
            row.append(max(row[j], prev[j + 1], prev[j] + int(letter == other)))
        prev = row
    n = prev[-1]
    return fraction(n, len(x) + len(y) - n)


@dataclass
class Positions:
    """The observations for one word or unbroken Collection."""

    frequency: int = 0
    contexts: set[int] = field(default_factory=set)
    narrow: set[int] = field(default_factory=set)
    signed: set[int] = field(default_factory=set)
    left: set[int] = field(default_factory=set)
    right: set[int] = field(default_factory=set)
    unsigned: set[int] = field(default_factory=set)
    reflected: set[int] = field(default_factory=set)
    origins: set[int] = field(default_factory=set)

    def neighbors(self, widths: Counter[int]) -> None:
        """Separate the positions and retain both orientations for control."""
        for key in self.contexts:
            left, right = split(key)
            self.left.add(left)
            self.right.add(right)
            self.signed.add(-left)
            self.signed.add(right)
            self.reflected.add(left)
            self.reflected.add(-right)
            self.unsigned.add(left)
            self.unsigned.add(right)
            if 2 <= widths[key] <= NARROW:
                self.narrow.add(key)


def observe(
    source: Iterable[str], selected: set[Words]
) -> tuple[dict[Words, Positions], dict[str, int]]:
    """Read English training text alone. Count all occupants for frame width."""
    records = {words: Positions() for words in selected}
    vocabulary = {"<Start>": START, "<End>": END}

    def encode(word: str) -> int:
        return vocabulary.setdefault(word, len(vocabulary) + 1)

    single: dict[int, Positions] = {}
    sequences: dict[tuple[int, ...], Positions] = {}
    lengths: dict[int, set[int]] = defaultdict(set)
    for words in sorted(records):
        codes = tuple(map(encode, words))
        if len(codes) == 1:
            single[codes[0]] = records[words]
        else:
            sequences[codes] = records[words]
            lengths[codes[0]].add(len(codes))
    all_frames: dict[int, set[int]] = defaultdict(set)
    for line in source:
        ids = tuple(map(encode, line.casefold().split()))
        row = (START, *ids, END)
        for i, word in enumerate(ids, 1):
            key = frame(row[i - 1], row[i + 1])
            all_frames[word].add(key)
            if word in single:
                entry = single[word]
                entry.frequency += 1
                entry.origins.update(ids)
            if word in lengths:
                for width in lengths[word]:
                    stop = i + width
                    if stop < len(row) and (part := sequences.get(row[i:stop])):
                        part.frequency += 1
                        part.contexts.add(frame(row[i - 1], row[stop]))
    if len(vocabulary) >= LIMIT:
        raise ValueError("Use a wider frame key")
    finish(all_frames, single, sequences)
    return records, vocabulary


def finish(
    all_frames: dict[int, set[int]],
    single: dict[int, Positions],
    sequences: dict[tuple[int, ...], Positions],
) -> None:
    """Compute paired and individual columns after observing all single Masses."""
    widths: Counter[int] = Counter()
    for frames in all_frames.values():
        widths.update(frames)
    for uid, entry in single.items():
        entry.contexts = all_frames[uid]
        entry.neighbors(widths)
        entry.origins.discard(uid)
    for entry in sequences.values():
        entry.neighbors(widths)


WORD = ("frequency", "row", "side", "signed", "mirror", "both", "narrow")


def product(a: Positions, b: Positions) -> Fraction:
    """Form all possible frames from separately observed left and right Masses."""
    shared = len(a.left & b.left) * len(a.right & b.right)
    union = len(a.left) * len(a.right) + len(b.left) * len(b.right) - shared
    return fraction(shared, union)


def compare(a: Positions, b: Positions) -> dict[str, Fraction]:
    """Ask which sets a pair of different Masses have in common."""
    k = len(a.contexts & b.contexts)
    total = len(a.contexts) + len(b.contexts) - k
    return {
        "frequency": fraction(
            min(a.frequency, b.frequency), max(a.frequency, b.frequency)
        ),
        "row": overlap(a.origins, b.origins),
        "side": overlap(a.unsigned, b.unsigned),
        "signed": overlap(a.signed, b.signed),
        "mirror": overlap(a.signed, b.reflected),
        "both": fraction(k, total),
        "narrow": fraction(len(a.narrow & b.narrow), total),
        "product": product(a, b),
    }


def chunks(words: Words, other: Words) -> Iterator[tuple[Words, ...]]:
    """At each altered position, list the unbroken Collections ending there."""
    for interval in intervals(words, other):
        for i in range(1, len(interval) + 1):
            yield tuple(interval[j:i] for j in range(i))


def required(a: Words, b: Words) -> Iterator[Words]:
    """Request evidence for every changed word and unbroken piece of an interval."""
    for group in chunks(a, b):
        yield from group


def partition(
    a: Words,
    b: Words,
    match: Callable[[Words, Words], Fraction],
    *,
    reverse: bool = False,
) -> Fraction:
    """Try all ordered alignments of intervals, permitting skips and subdivision."""
    x = tuple(chunks(a, b))
    y = tuple(chunks(b, a))
    if reverse:
        y = tuple(tuple(w[::-1] for w in group) for group in chunks(b[::-1], a))
    best = [[ZERO] * (len(y) + 1)]
    for i, endings in enumerate(x, 1):
        row = [ZERO]
        for j, others in enumerate(y, 1):
            score = max(row[j - 1], best[i - 1][j])
            for u in endings:
                for v in others:
                    weight = match(u, v)
                    if weight:
                        prior = best[i - len(u)][j - len(v)]
                        score = max(score, prior + min(len(u), len(v)) * weight)
            row.append(score)
        best.append(row)
    return best[-1][-1]


def contains(short: str, long: str) -> bool:
    """Check for a sequence of at least two letters preserved in the same order."""
    remaining = iter(long)
    return len(short) >= 2 and all(c in remaining for c in short)


def letter_data(x: Words, y: Words) -> dict[str, Fraction]:
    """Keep simple spelling and length controls separate from word positions."""
    left = "".join(c for w in x for c in w if c.isalnum())
    right = "".join(c for w in y for c in w if c.isalnum())
    return {
        "length": Fraction(-abs(len(left) - len(right))),
        "letters": spelling(x, y),
        "contained": Fraction(int(contains(left, right) or contains(right, left))),
    }


@dataclass
class Reader:
    """Use only English words and their observed positions to score a pairing."""

    records: dict[Words, Positions]
    vocab: dict[str, int]
    scores: dict[tuple[str, str], dict[str, Fraction]] = field(default_factory=dict)

    def lookup(self, a: str, b: str) -> dict[str, Fraction]:
        """Reuse the same evidence for each unordered pair."""
        key = (a, b) if a < b else (b, a)
        if key not in self.scores:
            self.scores[key] = compare(self.records[(a,)], self.records[(b,)])
        return self.scores[key]

    def match(self, a: Words, b: Words) -> Fraction:
        """Compare two unbroken intervals by their two outside positions."""
        if len(a) == len(b) == 1:
            return self.lookup(a[0], b[0])["both"]
        return overlap(self.records[a].contexts, self.records[b].contexts)

    def variation(self, a: Words, b: Words, method: str) -> Fraction:
        """Control the same partitioning with different evidence."""
        if len(a) == len(b) == 1:
            return self.lookup(a[0], b[0])[method]
        x, y = self.records[a], self.records[b]
        if method == "frequency":
            return fraction(
                min(x.frequency, y.frequency), max(x.frequency, y.frequency)
            )
        if method == "product":
            return product(x, y)
        if method == "signed":
            return overlap(x.signed, y.signed)
        raise ValueError(method)

    def one(self, a: Words, b: Words) -> dict[str, Fraction]:
        """Construct all comparisons without labels, source IDs, owners or groups."""
        x, y = residue(a, b), residue(b, a)
        result = {
            "mass": Fraction(sum(w in b for w in a)),
            **letter_data(x, y),
            "common": Fraction(sum(self.records[(w,)].frequency for w in y)),
        }
        for method in WORD:
            result[method] = self.ordered(x, y, method)
        result["reversed"] = self.ordered(x, y[::-1], "both")
        result["interval"] = align(intervals(a, b), intervals(b, a), self.match)
        result["pieces"] = partition(a, b, self.match)
        result["backward"] = partition(a, b, self.match, reverse=True)
        for key in ("frequency", "signed", "product"):
            result[f"pieces_{key}"] = self.control(a, b, key)
        return result

    def control(self, a: Words, b: Words, key: str) -> Fraction:
        """Recalculate a partition score changing only the comparison of intervals."""
        return partition(a, b, lambda x, y: self.variation(x, y, key))

    def ordered(self, x: Words, y: Words, method: str) -> Fraction:
        """Align by the strongest sum of the chosen kinds of similarity."""
        return align(x, y, lambda a, b: self.lookup(a, b)[method])
