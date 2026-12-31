"""Move any shared interval between a question and the next turn."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.answers.conversations import dialogues, extracts
from ai.training.answers.discover import Words, fold

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.answers.conversations import Turns
    from ai.training.completion.index import Index

type Edges = tuple[Words, Words]
type Origin = tuple[int, str]
type Changes = dict[Origin, str]
type Ranking = tuple[int, ...]


def training(source: str) -> Iterator[Turns]:
    """Retain training order within each text for ties."""
    if source in {"tatoeba", "both"}:
        yield from dialogues("train")
    if source in {"pg19", "both"}:
        yield from extracts("train")


def alignments(q: Words, a: Words) -> set[tuple[int, str, str]]:
    """Align on every word used exactly once on each side."""
    votes = set()
    for i, w in enumerate(q):
        if not w[0].isalpha() or q.count(w) != 1 or a.count(w) != 1:
            continue
        j = a.index(w)
        for d in (-1, 1):
            if 0 <= i + d < len(q) and 0 <= j + d < len(a):
                x, y = q[i + d], a[j + d]
                if x[0].isalpha() and y[0].isalpha():
                    votes.add((d, x, y))
    return votes


def learn(rows: Iterable[Turns]) -> Changes:
    """Retain changes with at least twenty votes and four times the next count."""
    votes: dict[Origin, Counter[str]] = defaultdict(Counter)
    for pair in rows:
        for d, x, y in alignments(fold(pair.question), fold(pair.answer)):
            votes[(d, x)][y] += 1
    changes = {}
    for origin, column in sorted(votes.items()):
        (winner, count), *other = column.most_common(2)
        if (
            winner != origin[1]
            and count >= 20
            and (not other or count >= 4 * other[0][1])
        ):
            changes[origin] = winner
    return changes


def move(words: Words, changes: Changes, *, reverse: bool = False) -> Words:
    """Require a following anchor at -1 and a preceding one at +1."""
    result = list(words)
    for i, w in enumerate(words):
        for d in (-1, 1):
            k = (-d if reverse else d, w)
            if 0 <= i - d < len(words) and words[i - d][0].isalpha() and k in changes:
                result[i] = changes[k]
    return tuple(result)


def parts(question: Words) -> Iterator[tuple[Edges, Words]]:
    """Keep a nonempty question beginning and vary an interval after it."""
    for i in range(1, len(question)):
        if not question[i][0].isalpha():
            continue
        for j in range(i + 1, len(question) + 1):
            if question[j - 1][0].isalpha():
                yield (question[:i], question[j:]), question[i:j]


class Order(NamedTuple):
    """The two ends that remain in an answer after the shared interval moves."""

    left: Words
    right: Words
    old: Words
    row: int
    original: Words


def agreed(old: Words, inside: Words, changes: Changes) -> bool:
    """Require immediate unchanged support for each deviation in an old transfer."""
    for t, (x, y) in enumerate(zip(old, inside, strict=True)):
        if x == y:
            continue
        if not any(
            0 <= t - d < len(old)
            and changes.get((d, x)) == y
            and old[t - d] == inside[t - d]
            and old[t - d][0].isalpha()
            for d in (-1, 1)
        ):
            return False
    return True


def orders(
    q: Words, a: Words, number: int, changes: Changes
) -> Iterator[tuple[Edges, Order]]:
    """Find contiguous agreements, allowing locally corroborated changes."""
    if a[-1] not in {".", "!"} or any(w in {".", "!", "?"} for w in a[:-1]):
        return
    for i in range(1, len(q)):
        if not q[i][0].isalpha():
            continue
        for j, w in enumerate(a):
            if q[i] != w and changes.get((-1, q[i])) != w:
                continue
            shared = False
            for k in range(min(len(q) - i, len(a) - j)):
                x, y = q[i + k], a[j + k]
                if x == y:
                    shared |= x[0].isalpha()
                elif not (
                    (k and changes.get((1, x)) == y) or changes.get((-1, x)) == y
                ):
                    break
                if not (shared and x[0].isalpha()):
                    continue
                # A change before an anchor cannot be licensed at the right edge.
                old = q[i : i + k + 1]
                inside = a[j : j + k + 1]
                if old != inside and not agreed(old, inside, changes):
                    continue
                left, right = a[:j], a[j + k + 1 :]
                if any(m[0].isalpha() for m in (*left, *right)):
                    yield (q[:i], q[i + k + 1 :]), Order(left, right, old, number, a)


class Source(NamedTuple):
    """Row number in the dialogue training set and its answer."""

    row: int
    answer: Words


class Evidence:
    """Save just the alignments usable at one of the requested positions."""

    def __init__(self, source: str, questions: Iterable[Words]) -> None:
        """Every request can be indexed on its own without changing the answers."""
        self.changes = learn(training(source))
        heads = set()
        ends = set()
        for q in questions:
            heads.update(q[:i] for i in range(len(q) + 1))
            ends.update(pair for pair, _ in parts(q))
        self.rows: dict[Edges, list[Order]] = defaultdict(list)
        self.support: dict[tuple[Edges, Words, Words], set[Words]] = defaultdict(set)
        self.questions: set[Words] = set()
        self.replies: dict[Words, Counter[Words]] = defaultdict(Counter)
        self.first: dict[tuple[Words, Words], int] = {}
        for n, item in enumerate(training(source)):
            q, a = fold(item.question[:-1]), fold(item.answer)
            if q in heads:
                self.questions.add(q)
            for i in range(len(q) + 1):
                head = q[:i]
                if head not in heads:
                    break
                self.replies[head][a] += 1
                self.first.setdefault((head, a), n)
            if q[:1] not in heads:
                continue
            for loc, order in orders(q, a, n, self.changes):
                if loc in ends:
                    self.rows[loc].append(order)
                    self.support[(loc, order.left, order.right)].add(order.old)

    def nearby(self, q: Words, minimum: int) -> Source:
        """Take the most frequent reply after the longest supported beginning."""
        for width in range(len(q), -1, -1):
            head = q[:width]
            if head not in self.replies:
                continue
            answer, count = self.replies[head].most_common(1)[0]
            if count >= minimum or width == 0:
                return Source(self.first[(head, answer)], answer)
        raise ValueError("No training replies")


class Proposal(NamedTuple):
    """One source, one interval exchange and the revised complete reply."""

    order: Order
    edges: Edges
    echo: Words
    revised: Words
    support: int
    width: int

    def source(self) -> Source:
        """Use the order to place the changed echo."""
        return Source(
            self.order.row, (*self.order.left, *self.revised, *self.order.right)
        )

    def priorities(self) -> dict[str, Ranking]:
        """Try the old words, case-independent positions and repeated orders."""
        left, right = map(len, self.edges)
        same = left + right
        tie = (
            -abs(len(self.echo) - len(self.order.old)),
            -len(self.order.left) - len(self.order.right),
            -self.order.row,
        )
        mass = (same, left, *tie)
        joined = (
            self.width,
            int(self.support > 1),
            same,
            left,
            self.support,
            *tie,
        )
        result: dict[str, Ranking] = {"literal": mass, "joined": joined}
        supported = self.support > 1 or (
            len(self.order.old) >= 2 and abs(len(self.echo) - len(self.order.old)) <= 2
        )
        if self.width == 3 and left >= 2 and supported:
            result["trusted"] = joined
        return result


class Writer:
    """Construct a whole response or take one with the same opening."""

    def __init__(self, evidence: Evidence, indexes: list[Index]) -> None:
        """Cache positional checks across prompts."""
        self.evidence = evidence
        self.indexes = indexes
        self.observed: dict[Words, bool] = {}

    def seen(self, words: Words) -> bool:
        """Look for one uninterrupted Collection in any training text."""
        if words not in self.observed:
            self.observed[words] = any(
                index.contains(index.encode(words)) for index in self.indexes
            )
        return self.observed[words]

    def width(self, left: Words, middle: Words, right: Words) -> int:
        """Check both joins and the changed words at two and three positions."""
        w = (*left, *middle, *right)
        for size in (2, 3):
            if any(
                not self.seen(w[i : i + size])
                for i in range(
                    max(0, len(left) - size + 1),
                    min(len(w) - size + 1, len(left) + len(middle)),
                )
            ):
                return size - 1
        return 3

    def offers(self, q: Words) -> Iterator[Proposal]:
        """Put the new interval into the position seen in the reply, preserving End."""
        for loc, echo in parts(q):
            if loc not in self.evidence.rows:
                continue
            revised = move(echo, self.evidence.changes)
            for order in self.evidence.rows[loc]:
                left, right, old, _, _ = order
                if old == echo or q[0] == (left or revised)[0]:
                    continue
                if not any(w[0].isalpha() and w not in q for w in (*left, *right)):
                    continue
                count = len(self.evidence.support[(loc, left, right)])
                yield Proposal(
                    order, loc, echo, revised, count, self.width(left, revised, right)
                )

    def select(self, q: Words) -> dict[str, Proposal]:
        """Rank eligible orders without inspecting any reference ending."""
        scores: dict[str, Ranking] = {}
        chosen: dict[str, Proposal] = {}
        for proposal in self.offers(q):
            for rule, rank in proposal.priorities().items():
                if rule not in scores or rank > scores[rule]:
                    scores[rule] = rank
                    chosen[rule] = proposal
        return chosen
