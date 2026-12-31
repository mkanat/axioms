"""Choose a changing Collection by its positions within the supplied rows."""

from __future__ import annotations

from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.inquiries.changes.natural import intervals
from ai.training.inquiries.data import fold

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.inquiries.data import Prompt, Words

type Mark = tuple[str, str, int]
type Pair = tuple[str, str, str, int, int]

CHOICES = (
    "first",
    "order",
    "signed",
    "reverse",
    "distance",
    "adjacent",
    "distant",
    "together",
    "unique",
)


class Positions(NamedTuple):
    """The observations made after centering on the common origin words."""

    before: set[tuple[str, str]]
    moves: set[Mark]
    pairs: set[Pair]

    def unsigned(self) -> set[Mark]:
        """Drop direction while keeping distinct observations only once."""
        return {(x, w, abs(d)) for x, w, d in self.moves}


def geometry(row: Words, variables: set[int], constants: set[int]) -> Positions:
    """Make all signed observations in one row, including both-origin ones."""
    named = [(i, row[i]) for i in variables]
    before = {(x, y) for i, x in named for j, y in named if i < j and x != y}
    moves = {(x, row[k], k - i) for i, x in named for k in constants if k != i}
    pairs = {
        (x, y, row[k], k - i, k - j)
        for i, x in named
        for j, y in named
        if x < y
        for k in constants
        if k not in {i, j}
    }
    return Positions(before, moves, pairs)


class Offer(NamedTuple):
    """A contiguous answer and counts held fixed until election."""

    words: Words
    shared: int
    scores: dict[str, int]


def evaluate(p: Words, ask: Words, stable: set[int]) -> Offer | None:
    """Require one remaining interval and two different common variable Masses."""
    row = fold(p)
    changing = set(range(len(p))) - stable
    pivots = {i for i in changing if row[i] in ask}
    names = {row[i] for i in pivots}
    if len(names) < 2:
        return None
    free = changing - pivots
    if not free or max(free) - min(free) + 1 != len(free):
        return None
    fixed = {row[i] for i in stable}
    r = geometry(row, pivots, stable)
    q = geometry(
        ask,
        {i for i, w in enumerate(ask) if w in names},
        {i for i, w in enumerate(ask) if w in fixed},
    )
    common = r.moves & q.moves
    adjacent = sum(abs(d) == 1 for _, _, d in common)
    counts = {
        "first": 0,
        "order": len(r.before & q.before),
        "signed": len(common),
        "reverse": len(r.moves & {(x, w, -d) for x, w, d in q.moves}),
        "distance": len(r.unsigned() & q.unsigned()),
        "adjacent": adjacent,
        "distant": len(common) - adjacent,
        "together": len(r.pairs & q.pairs),
    }
    return Offer(p[min(free) : max(free) + 1], len(names), counts)


def propose(q: Prompt) -> Iterator[Offer]:
    """Find equally long rows and enumerate offers in paragraph order."""
    pieces = [s.text(q.passage) for s in intervals(q.passage)]
    columns: dict[int, list[Words]] = defaultdict(list)
    for r in pieces:
        columns[len(r)].append(fold(r))
    fixed = {}
    for width, rows in columns.items():
        if len(rows) > 1:
            stable = {
                i for i, w in enumerate(zip(*rows, strict=True)) if len(set(w)) == 1
            }
            if sum(rows[0][i].isalpha() for i in stable) >= 2:
                fixed[width] = stable
    ask = fold(q.question)
    for r in pieces:
        if len(r) in fixed and (offer := evaluate(r, ask, fixed[len(r)])):
            yield offer


def predict(q: Prompt) -> dict[str, Words]:
    """Compare all nine choices on a common set of possible answers."""
    offers = list(propose(q))
    if not offers:
        return dict.fromkeys(CHOICES, ())
    best = max(o.shared for o in offers)
    leaders = [o for o in offers if o.shared == best]
    reply = {}
    for k in CHOICES[:-1]:
        reply[k] = max(leaders, key=lambda o, k=k: o.scores[k]).words
    top = max(o.scores["signed"] for o in leaders)
    chosen = {o.words for o in leaders if o.scores["signed"] == top}
    reply["unique"] = reply["signed"] if len(chosen) == 1 and top else ()
    return reply
