"""Use the positions of two words to align speakers through a third person."""

from __future__ import annotations

from collections import Counter, defaultdict, deque
from math import comb
from sys import intern
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.speech.prepare import turns

from .observe import END, STEPS, letters

if TYPE_CHECKING:
    from collections.abc import Iterator

    from .observe import Words

type Dyad = tuple[str, str]
type History = dict[str, dict[str, int]]
type Counts = tuple[int, int, int, int]

LIMIT = 6


class Exchange(NamedTuple):
    """Two identities in order, plus the opening of the current turn only."""

    row: int
    debate: str
    speaker: str
    previous: str
    pattern: str
    words: Words

    @property
    def pair(self) -> Dyad:
        """A direction-independent key."""
        return undirected(self.speaker, self.previous)


def undirected(x: str, y: str) -> Dyad:
    """Keep the identities, discarding order."""
    return (x, y) if x < y else (y, x)


def exchanges(part: str) -> Iterator[Exchange]:
    """Keep a switch between two known speakers with no gap in the record."""
    past: deque[str] = deque(maxlen=5)
    debate = ""
    for turn in turns(part):
        if turn.gap or turn.debate != debate or turn.speaker == "-":
            past.clear()
        debate = turn.debate
        if turn.speaker == "-":
            continue
        person = intern(turn.speaker)
        past.append(person)
        if len(past) < 2 or past[-2] == person:
            continue
        text = tuple(intern(w.casefold()) for w in turn.words[: LIMIT + STEPS])
        yield Exchange(
            turn.row,
            intern(debate),
            person,
            past[-2],
            intern(letters(past)),
            text if len(text) == LIMIT + STEPS else (*text, END),
        )


def order(counts: Counter[str]) -> Words:
    """Rank a column by its observed counts, then by spelling."""
    return tuple(sorted(counts, key=lambda w: (-counts[w], w)))


class Anchors(NamedTuple):
    """Two first-column Masses that precede the same second-column Masses."""

    first: str
    second: str
    following: frozenset[str]

    def read(self, words: Words, width: int) -> int:
        """Compare the first matching occurrence to the two observed occupants."""
        for i in range(min(width, len(words) - 1)):
            if words[i + 1] in self.following:
                if words[i] == self.first:
                    return 1
                if words[i] == self.second:
                    return -1
        return 0

    def word(self, choice: int, backup: str) -> str:
        """Convert a signed preference back to the corresponding Mass."""
        return {1: self.first, -1: self.second, 0: backup}[choice]


def discover(train: list[Exchange]) -> Anchors:
    """Find the second Mass with the most frequent runner-up in the first slot."""
    columns: dict[str, Counter[str]] = defaultdict(Counter)
    for t in train:
        if len(t.words) >= 2 and t.words[1] != END:
            columns[t.words[1]][t.words[0]] += 1
    top = {w: order(c)[:2] for w, c in columns.items() if len(c) >= 2}
    ranking = sorted(top, key=lambda w: (-columns[w][top[w][1]], w))
    a, b = top[ranking[0]]
    found: set[str] = set()
    for w in ranking:
        if set(top[w]) == {a, b} and min(columns[w][a], columns[w][b]) >= 1000:
            print("Anchor", w, a, columns[w][a], b, columns[w][b], columns[w].total())
            found.add(w)
    return Anchors(a, b, frozenset(found))


def openings(train: list[Exchange], anchors: Anchors) -> dict[Words, list[Exchange]]:
    """Retain complete prompts with both Masses common at the next position."""
    eligible: dict[Words, list[Exchange]] = {}
    a, b, _ = anchors
    for k in range(1, LIMIT + 1):
        counts = Counter(t.words[:k] for t in train if len(t.words) > k)
        groups: dict[Words, list[Exchange]] = defaultdict(list)
        for t in train:
            if len(t.words) > k and counts[t.words[:k]] >= 200:
                groups[t.words[:k]].append(t)
        for prefix, rows in groups.items():
            c = Counter(r.words[k] for r in rows)
            if (
                set(order(c)[:2]) == {a, b}
                and min(c[a], c[b]) >= 100
                and (c[a] + c[b]) * 5 >= 4 * c.total()
            ):
                eligible[prefix] = rows
    return eligible


def direction(value: int) -> int:
    """Treat a tie as no preference."""
    return int(value > 0) - int(value < 0)


class Record(NamedTuple):
    """The same observations indexed by current, preceding, or either speaker."""

    current: History
    previous: History
    either: History


def relations(train: list[Exchange], anchors: Anchors, width: int) -> Record:
    """Keep one choice per pair, resolving disagreements by witnessed turns."""
    directed: Counter[Dyad] = Counter()
    either: Counter[Dyad] = Counter()
    for t in train:
        if value := anchors.read(t.words, width):
            directed[(t.speaker, t.previous)] += value
            either[t.pair] += value
    current: History = defaultdict(dict)
    previous: History = defaultdict(dict)
    combined: History = defaultdict(dict)
    for (x, y), value in directed.items():
        if value:
            current[x][y] = previous[y][x] = direction(value)
    for (x, y), value in either.items():
        if value:
            combined[x][y] = combined[y][x] = direction(value)
    both = [
        (directed[(x, y)], directed[(y, x)])
        for x, y in either
        if (x, y) in directed and (y, x) in directed
    ]
    print(
        "Pair evidence",
        width,
        len(either),
        "both orders",
        len(both),
        "agree",
        sum(x * y > 0 for x, y in both),
        "disagree",
        sum(x * y < 0 for x, y in both),
    )
    return Record(current, previous, combined)


def common(history: History, x: str, y: str) -> Counts:
    """Count shared origins with each ordered choice, once per third speaker."""
    a, b = history.get(x, {}), history.get(y, {})
    counts = [0, 0, 0, 0]
    for z in a.keys() & b.keys():
        counts[2 * int(a[z] < 0) + int(b[z] < 0)] += 1
    return counts[0], counts[1], counts[2], counts[3]


def preference(row: Counter[int]) -> int:
    """Require a three-to-one preference before a common origin can vote."""
    a, b = row[1], row[-1]
    if a + b < 100 or max(a, b) < 3 * min(a, b):
        return 0
    return direction(a - b)


def rule(history: History) -> Counts:
    """Learn the association from three witnessed speaker pairs in training."""
    rows: list[Counter[int]] = [Counter() for _ in range(4)]
    distinct: list[Counter[int]] = [Counter() for _ in range(4)]
    for x, links in history.items():
        for y, value in links.items():
            for row, unique, n in zip(
                rows, distinct, common(history, x, y), strict=True
            ):
                row[value] += n
                unique[value] += int(n > 0)
    votes = []
    for i, row in enumerate(rows):
        votes.append(preference(row))
        print(
            "Third-person column",
            i,
            row[1],
            row[-1],
            "distinct ordered pairs",
            distinct[i][1],
            distinct[i][-1],
            "vote",
            votes[-1],
        )
    return votes[0], votes[1], votes[2], votes[3]


def choose(counts: Counts, votes: Counts) -> int:
    """Use the majority of third-person votes. Abstain in a tie."""
    return direction(sum(n * v for n, v in zip(counts, votes, strict=True)))


def permutation(counts: Counts, votes: Counts) -> Counter[int]:
    """Count all placements of one person's Masses over the same common set."""
    m = sum(counts)
    a = counts[0] + counts[1]
    b = counts[0] + counts[2]
    possible: Counter[int] = Counter()
    for overlap in range(max(0, a + b - m), min(a, b) + 1):
        candidate = (overlap, a - overlap, b - overlap, m - a - b + overlap)
        possible[choose(candidate, votes)] += comb(a, overlap) * comb(
            m - a, b - overlap
        )
    return possible


def farther(
    history: History, x: str, y: str, votes: Counts, seen: set[Dyad] | None = None
) -> Counts:
    """Infer a missing Y-Z relationship through U before aligning X and Y.

    X-Z and Y-U are witnessed. Exclude any Z common to X and Y, any U
    already linked to X, and both endpoints from the interior. A Z that
    can supply a vote this way still contributes just once. Supplying seen
    also forbids a shortcut through any prior adjacent turn pair.
    """
    a, b = history.get(x, {}), history.get(y, {})
    counts = [0, 0, 0, 0]
    for z in a.keys() - b.keys() - {x, y}:
        if seen is not None and undirected(y, z) in seen:
            continue
        links = history.get(z, {})
        inner = 0
        for u in (b.keys() & links.keys()) - a.keys() - {x, y}:
            if seen is not None and undirected(x, u) in seen:
                continue
            inner += votes[2 * int(b[u] < 0) + int(links[u] < 0)]
        if inner:
            counts[2 * int(a[z] < 0) + int(inner < 0)] += 1
    return counts[0], counts[1], counts[2], counts[3]
