"""Learn two-row changes of position from a paragraph, a question and an answer."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from hashlib import sha256
from itertools import pairwise
from typing import TYPE_CHECKING, NamedTuple

from ai.training.inquiries.data import fold, training

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable, Iterator

    from ai.training.inquiries.data import Example, Words


class Form(NamedTuple):
    """Keep the opening literal and move the answer (0) and body pieces (1, 2)."""

    head: Words
    order: tuple[int, ...]
    gaps: tuple[Words, ...]

    def render(self, pieces: tuple[Words, ...]) -> tuple[Words, Words]:
        """Arrange the known intervals around the position of the answer."""
        out: list[str] = []
        slot = 0
        for k, i in enumerate(self.order):
            if k:
                out.extend(self.gaps[k - 1])
            if i:
                out.extend(pieces[i - 1])
            else:
                slot = len(out)
        return tuple(out[:slot]), tuple(out[slot:])

    def view(self) -> str:
        """Render a statement with placeholders, for a trace only."""
        key = ("A", "X", "Y")
        text = []
        for i, z in enumerate(self.order):
            if i:
                text.extend(self.gaps[i - 1])
            text.append(key[z])
        question = " ".join((*self.head, *key[1 : len(self.order)]))
        return question + " → " + " ".join(text)


class Fit(NamedTuple):
    """Describe a complete observed arrangement including its endpoints."""

    form: Form
    pieces: tuple[Words, ...]
    start: int
    stop: int
    answer: int


def positions(row: Words, text: Words) -> Iterator[int]:
    """Find every complete occurrence, including overlaps."""
    if not text:
        return
    a = 0
    while True:
        try:
            i = row.index(text[0], a)
        except ValueError:
            return
        if row[i : i + len(text)] == text:
            yield i
        a = i + 1


def pieces(body: Words) -> Iterator[tuple[Words, ...]]:
    """Try either one intact Collection or all cuts into two nonempty pieces."""
    if body:
        yield (body,)
        for j in range(1, len(body)):
            yield body[:j], body[j:]


def placements(
    row: Words, start: int, answer: Words, parts: tuple[Words, ...], width: int
) -> Iterator[tuple[int, ...]]:
    """Enumerate disjoint intervals in a span bounded by total intervening width."""
    low = max(0, start - width - sum(map(len, parts)))
    high = start + len(answer) + width + sum(map(len, parts))
    local = row[low:high]
    first = parts[0]
    for k in positions(local, first):
        i = k + low
        if i < start + len(answer) and start < i + len(first):
            continue
        if len(parts) == 1:
            yield start, i
            continue
        second = parts[1]
        for m in positions(local, second):
            j = m + low
            if j < start + len(answer) and start < j + len(second):
                continue
            if j < i + len(first) and i < j + len(second):
                continue
            if j != i + len(first):
                yield start, i, j


HEAD = 4
BRIDGE = 3


def fits(p: Words, q: Words, a: Words, *, last: str) -> Iterator[Fit]:
    """Match all body positions once. Allow short observed intervals between blocks."""
    if not a or last in a:
        return
    for start in positions(p, a):
        for n in range(1, min(HEAD + 1, len(q))):
            body = q[n:]
            if last in body:
                continue
            for parts in pieces(body):
                for slots in placements(p, start, a, parts, BRIDGE):
                    ends = tuple(
                        x + len(y) for x, y in zip(slots, (a, *parts), strict=True)
                    )
                    low, high = min(slots), max(ends)
                    if high - low > len(body) + len(a) + BRIDGE or last in p[low:high]:
                        continue
                    order = tuple(sorted(range(len(slots)), key=slots.__getitem__))
                    gaps = tuple(p[ends[i] : slots[j]] for i, j in pairwise(order))
                    yield Fit(Form(q[:n], order, gaps), parts, low, high, start)


@dataclass(slots=True)
class Support:
    """Count a paragraph once per arrangement. Demand variation at every moving part."""

    count: int = 0
    complete: int = 0
    title: int = 0
    examples: list[int] = field(default_factory=list)


@dataclass(slots=True)
class Group:
    """Retain the evidence required to demonstrate different fillings."""

    rows: set[bytes] = field(default_factory=set)
    seen: dict[int, set[Words]] = field(default_factory=lambda: defaultdict(set))
    support: Support = field(default_factory=Support)

    def add(
        self, source: tuple[bytes, int, Words], fit: Fit, a: Words, end: str
    ) -> None:
        """Only the first eligible alignment of each paragraph supplies evidence."""
        id_, index, p = source
        if id_ in self.rows:
            return
        self.rows.add(id_)
        record = self.support
        if record.count < 3:
            record.examples.append(index)
        record.count += 1
        record.title += int(p[fit.start][0].isupper())
        record.complete += int(
            (fit.start == 0 or p[fit.start - 1] == end)
            and (fit.stop == len(p) or p[fit.stop] == end)
        )
        for i, value in enumerate((a, *fit.pieces)):
            if len(self.seen[i]) < 2:
                self.seen[i].add(value)

    def varies(self) -> bool:
        """Require three different paragraphs and two distinct fillings per part."""
        return self.support.count >= 3 and all(len(z) >= 2 for z in self.seen.values())


def most(counts: Counter[str]) -> str:
    """Select the most common Mass, then the alphabetically first."""
    return min(counts, key=lambda w: (-counts[w], w))


class Record(NamedTuple):
    """Store the proposed rule, its source evidence and both terminal marks."""

    q_end: str
    p_end: str
    examples: int
    matched: int
    all_forms: int
    rules: dict[Form, Support]
    left: Counter[str]
    right: Counter[str]
    lengths: Counter[int]


def terminals(source: Callable[[], Iterable[Example]]) -> tuple[str, str]:
    """Find each most frequent final spelling, counting the same passage only once."""
    qlast: Counter[str] = Counter()
    plast: Counter[str] = Counter()
    seen: set[bytes] = set()
    for (p, q), _ in source():
        if p and q:
            qlast[q[-1].casefold()] += 1
            key = sha256("\0".join(fold(p)).encode()).digest()
            if key not in seen:
                seen.add(key)
                plast[p[-1].casefold()] += 1
    if not seen:
        raise ValueError("No complete rows")
    return most(qlast), most(plast)


def _edges(pair: tuple[Words, Words], left: Counter[str], right: Counter[str]) -> None:
    p, a = pair
    for at in positions(p, a):
        left[p[at - 1] if at else ""] += 1
        edge = at + len(a)
        right[p[edge] if edge < len(p) else ""] += 1


def observe(source: Callable[[], Iterable[Example]] = training) -> Record:
    """Align the moving Collections and count them."""
    q_end, p_end = terminals(source)
    numbers: dict[Form, Group] = defaultdict(Group)
    left: Counter[str] = Counter()
    right: Counter[str] = Counter()
    lengths: Counter[int] = Counter()
    matched = 0
    examples = 0
    for i, ((text, question), answer) in enumerate(source()):
        examples += 1
        p, q, a = fold(text), fold(question), fold(answer)
        if not a or not q:
            continue
        lengths[len(a)] += 1
        _edges((p, a), left, right)
        if q[-1] != q_end:
            continue
        key = sha256("\0".join(p).encode()).digest()
        found = False
        for fit in fits(p, q[:-1], a, last=p_end):
            numbers[fit.form].add((key, i, text), fit, a, p_end)
            found = True
        matched += int(found)
    rules = {form: g.support for form, g in numbers.items() if g.varies()}
    return Record(
        q_end, p_end, examples, matched, len(numbers), rules, left, right, lengths
    )
