"""Compare question and passage Masses as neighbors of the same origin."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from hashlib import sha256
from typing import TYPE_CHECKING, NamedTuple

from ai.training.inquiries.data import fold

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.inquiries.data import Prompt, Words

type Row = tuple[int, ...]
type Pair = tuple[int, int]
type Origins = dict[int, int]
type Counts = Counter[int]
type Families = dict[int, Origins]
GROUPS = (0, 1, 2)
type Group = tuple[int, ...]
MASK = (1 << 32) - 1
SHIFTS = {
    "signed": (1, -1),
    "reverse": (1, -1),
    "farther": (1, -1),
    "wider": (1, -1, 2, -2, 3, -3),
    "left": (1,),
    "right": (-1,),
    "topic": (),
    "both": (1, -1),
}


def group(passage: Words) -> int:
    """Partition by the same folded text across any input order."""
    h = sha256(" ".join(passage).encode()).digest()
    return int.from_bytes(h[:8], "big") % len(GROUPS)


class Paragraph(NamedTuple):
    """A single passage with all distinct questions attached."""

    words: Row
    questions: tuple[Row, ...]


@dataclass(slots=True)
class Batch:
    """Keep a single denominator contribution per distinct passage."""

    rows: list[Paragraph] = field(default_factory=list)
    offered: Counts = field(default_factory=Counter)
    available: Counts = field(default_factory=Counter)

    def count(self, row: Paragraph, alpha: bytearray) -> None:
        """Record A(x) and B(y) when the two membership tests permit them."""
        self.rows.append(row)
        p = set(row.words)
        questions = list(map(set, row.questions))
        self.offered.update(x for x in set.union(*questions) - p if alpha[x])
        self.available.update(y for y in p - set.intersection(*questions) if alpha[y])


@dataclass(slots=True)
class Bank:
    """Assign numbers only to save memory. No numerical identifier breaks a tie."""

    batches: tuple[Batch, ...] = field(
        default_factory=lambda: tuple(Batch() for _ in GROUPS)
    )
    terms: list[str] = field(default_factory=list)
    alpha: bytearray = field(default_factory=bytearray)
    anchor: bytearray = field(default_factory=bytearray)

    def build(self, prompts: Iterable[Prompt]) -> None:
        """Store case-folded visible rows. Ignore the number of identical copies."""
        ids: dict[str, int] = {}

        def encode(words: Words) -> Row:
            return tuple(ids.setdefault(w, len(ids)) for w in fold(words))

        passages: dict[Row, set[Row]] = defaultdict(set)
        for prompt in prompts:
            passages[encode(prompt.passage)].add(encode(prompt.question))
        if len(ids) > MASK:
            raise ValueError("Spelling too wide for compact keys")
        self.terms = list(ids)
        self.alpha = bytearray(w.isalpha() for w in self.terms)
        self.anchor = bytearray(w.isalnum() for w in self.terms)
        for p, questions in passages.items():
            index = group(tuple(self.terms[v] for v in p))
            self.batches[index].count(
                Paragraph(p, tuple(sorted(questions))), self.alpha
            )

    def margins(self, parts: Group = GROUPS) -> tuple[Counts, Counts]:
        """Read frequencies independently of any decision about an alignment."""
        a: Counts = Counter()
        b: Counts = Counter()
        for k in parts:
            a.update(self.batches[k].offered)
            b.update(self.batches[k].available)
        return a, b


def key(x: int, y: int) -> int:
    """Make a compact, collision-free ordered key for two spellings."""
    return (x << 32) | y


def pair(k: int) -> Pair:
    """Split an ordered pair back into the original numbers."""
    return k >> 32, k & MASK


class Columns:
    """Positions looked up in one supplied passage."""

    def __init__(self, p: Row, bank: Bank):
        """Index possible origins without discarding punctuation positions."""
        self.words = p
        self.where: dict[int, list[int]] = defaultdict(list)
        self.alpha = bank.alpha
        self.anchor = bank.anchor
        for i, v in enumerate(p):
            if self.anchor[v]:
                self.where[v].append(i)

    def steps(
        self, q: Row, i: int, given: Origins, mode: str
    ) -> Iterator[tuple[int, int]]:
        """Offer (j,d) when positions i and j have corresponding origins at -d."""
        p = self.words
        for d in SHIFTS[mode]:
            a = i - d
            if a < 0 or a >= len(q) or not self.anchor[q[a]]:
                continue
            shift = -d if mode == "reverse" else (d * 2 if mode == "farther" else d)
            for b in self.where.get(q[a], ()):
                j = b + shift
                if 0 <= j < len(p):
                    yield j, d
            s = given.get(q[a])
            if s is not None and q[a] != q[i]:
                for b in self.where.get(s, ()):
                    j = b + shift
                    if 0 <= j < len(p) and p[j] != s:
                        yield j, d

    def pairs(self, q: Row, given: Origins, mode: str) -> Iterator[int]:
        """Count candidates across every occurrence of a question-only word."""
        other = set(q)
        p = self.words
        for i, x in enumerate(q):
            if not self.alpha[x] or x in self.where:
                continue
            if mode == "both":
                shifts = set(self.steps(q, i, given, mode))
                for j, d in shifts:
                    if (
                        d > 0
                        and (j, -d) in shifts
                        and self.alpha[p[j]]
                        and p[j] not in other
                    ):
                        yield key(x, p[j])
            else:
                for j, _ in self.steps(q, i, given, mode):
                    y = p[j]
                    if self.alpha[y] and y not in other:
                        yield key(x, y)


def observe(
    bank: Bank, parts: Group, origins: Families, mode: str = "signed"
) -> Counts:
    """Count distinct paragraphs, including repeated uses at most once."""
    counts: Counts = Counter()
    for k in parts:
        given = origins.get(k, {})
        for p, qs in bank.batches[k].rows:
            cols = Columns(p, bank)
            choices: set[int] = set()
            for q in qs:
                choices.update(cols.pairs(q, given, mode))
            counts.update(choices)
    return counts


def unplaced(bank: Bank, minimum: int = 2) -> Counts:
    """Count every question-passage pairing without using any positions.

    Work by question spelling, using at most one copy per pair of one
    paragraph and an absent word in one or more of its questions.
    """
    offered, available = bank.margins()
    by_word: dict[int, list[tuple[int, set[int]]]] = defaultdict(list)
    targets: list[set[int]] = []
    for batch in bank.batches:
        for p, qs in batch.rows:
            index = len(targets)
            words = set(p)
            targets.append({v for v in words if available[v] >= minimum})
            omissions: dict[int, set[int]] = {}
            for q in qs:
                present = set(q)
                for x in present - words:
                    if offered[x] >= minimum:
                        omissions.setdefault(x, present.copy()).intersection_update(
                            present
                        )
            for x, repeated in omissions.items():
                by_word[x].append((index, repeated))
    out: Counts = Counter()
    for x, tokens in by_word.items():
        count: Counts = Counter()
        for i, excluded in tokens:
            count.update(targets[i] - excluded)
        out.update({key(x, y): n for y, n in count.items() if n >= minimum})
    return out
