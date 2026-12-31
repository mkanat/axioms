"""Write a turn from its opening by re-aligning the next column."""

from __future__ import annotations

from collections import Counter, defaultdict
from functools import cached_property
from typing import TYPE_CHECKING, NamedTuple

from .observe import END, ENTER, OPENING, RETURN, SIDES, STEPS

if TYPE_CHECKING:
    from collections.abc import Iterable, Sequence

    from .observe import Row, Words

MIN_PEOPLE = 8
MIN_EACH = 4
MIN_OPENS = 20
WIDTH = 6


class Column:
    """Occupants at one position, keeping each speaker's contributions."""

    def __init__(self, rows: Iterable[Row], at: int) -> None:
        """Count one token per training turn."""
        self.counts: Counter[str] = Counter()
        self.own: dict[str, Counter[str]] = defaultdict(Counter)
        for row in rows:
            word = row.words[at]
            self.counts[word] += 1
            self.own[row.person][word] += 1
        self.total = self.counts.total()

    def people(self, omit: str) -> int:
        """Count independent identities after removing the speaker of this prompt."""
        return len(self.own) - int(omit in self.own)

    @cached_property
    def totals(self) -> dict[str, int]:
        """Keep the speaker totals alongside each column."""
        return {p: c.total() for p, c in self.own.items()}

    def count(self, word: str, omit: str) -> tuple[int, int]:
        """Count rows containing this Mass and all rows at this position."""
        own = self.own.get(omit)
        if own:
            return self.counts[word] - own[word], self.total - self.totals[omit]
        return self.counts[word], self.total

    @cached_property
    def order(self) -> list[str]:
        """Start with the most frequent occupants. Break ties by spelling."""
        return sorted(self.counts, key=lambda w: (-self.counts[w], w))

    def best(self, omit: str) -> str:
        """Return the most frequent occupant attested by another speaker."""
        own = self.own.get(omit)
        if not own:
            return self.order[0]
        best = ""
        high = 0
        for word in self.order:
            if self.counts[word] < high:
                break
            n = self.counts[word] - own[word]
            if n > high or (n == high and word < best):
                best, high = word, n
        if high == 0:
            raise ValueError("Column has no other speaker")
        return best


class Openings:
    """Compare positions relative to Start in two sets of earlier turns."""

    def __init__(self, rows: Sequence[Row]) -> None:
        """Keep only turns with at least six actual Masses at the start."""
        self.sides: dict[str, list[Column]] = {}
        for side in SIDES:
            part = [r for r in rows if r.pattern == side and len(r.words) > OPENING]
            self.sides[side] = [Column(part, j) for j in range(OPENING)]

    def infer(self, words: Words, omit: str) -> str:
        """Each position votes for the side with the larger observed share."""
        votes = 0
        for j, word in enumerate(words[:OPENING]):
            a, n = self.sides[RETURN][j].count(word, omit)
            b, m = self.sides[ENTER][j].count(word, omit)
            if a + b >= MIN_OPENS:
                votes += int(a * m > b * n) - int(a * m < b * n)
        if votes:
            return RETURN if votes > 0 else ENTER
        return ""


class Prompt(NamedTuple):
    """The only inputs supplied to a column lookup."""

    person: str
    words: Words


class Options(NamedTuple):
    """Alternative occupants at exactly the same coordinates."""

    width: int
    direct: str
    returning: str
    entering: str
    personal: str
    front: str
    repeats: bool

    def choose(self, side: str) -> str:
        """Use the group-specific occupant or the shared column on abstention."""
        if side == RETURN:
            return self.returning
        if side == ENTER:
            return self.entering
        return self.direct


class Alignment:
    """Rows sharing a position relative to Start and the same preceding Collection."""

    def __init__(self, rows: list[Row], at: int) -> None:
        """Prepare the shared column before consulting a speaker pattern."""
        self.at = at
        self.rows = rows
        self.pooled = Column(rows, at)
        self.positions: dict[tuple[int, str], Column | None] = {}

    @cached_property
    def sides(self) -> tuple[Column, Column]:
        """Subdivide the same column by the two observed patterns."""
        return (
            Column((r for r in self.rows if r.pattern == RETURN), self.at),
            Column((r for r in self.rows if r.pattern == ENTER), self.at),
        )

    @cached_property
    def times(self) -> list[tuple[Column, Column]]:
        """Check the two choices on disjoint parts of the writing evidence."""
        cuts: list[tuple[Column, Column]] = []
        for early in (True, False):
            subset = [r for r in self.rows if (r.date < "2019") == early]
            cuts.append(
                (
                    Column((r for r in subset if r.pattern == RETURN), self.at),
                    Column((r for r in subset if r.pattern == ENTER), self.at),
                )
            )
        return cuts

    def repeats(self, a: str, b: str, omit: str) -> bool:
        """Require a preference for the same alternative in both periods."""
        return all(
            first.count(a, omit)[0] > first.count(b, omit)[0]
            and second.count(a, omit)[0] < second.count(b, omit)[0]
            for first, second in self.times
        )

    @cached_property
    def fronts(self) -> dict[tuple[int, str], list[Row]]:
        """Index the six earlier positions for the extra-origin control."""
        matched: dict[tuple[int, str], list[Row]] = defaultdict(list)
        for row in self.rows:
            for j, word in enumerate(row.words[:OPENING]):
                matched[(j, word)].append(row)
        return matched

    def earlier(self, query: Prompt, direct: str) -> str:
        """Use each of the first six positions directly as an additional origin."""
        votes: Counter[str] = Counter()
        for j, word in enumerate(query.words[:OPENING]):
            key = j, word
            if key not in self.positions:
                rows = self.fronts[key]
                self.positions[key] = (
                    Column(rows, self.at) if len(rows) >= MIN_PEOPLE else None
                )
            extra = self.positions[key]
            if extra is not None and extra.people(query.person) >= MIN_PEOPLE:
                votes[extra.best(query.person)] += 1
        if votes:
            return min(votes, key=lambda w: (-votes[w], w != direct, w))
        return direct

    def options(self, query: Prompt, width: int, *, controls: bool) -> Options:
        """Use identical fallback for both sides if either has little support."""
        omit = query.person
        direct = self.pooled.best(omit)
        a, b = self.sides
        returning = entering = front = personal = direct
        if min(a.people(omit), b.people(omit)) >= MIN_EACH:
            returning = a.best(omit)
            entering = b.best(omit)
        if controls:
            own = self.pooled.own.get(omit)
            if own:
                personal = min(own, key=lambda w: (-own[w], w))
            if self.at >= OPENING + WIDTH:
                front = self.earlier(query, direct)
        repeats = (
            controls
            and returning != entering
            and self.repeats(returning, entering, omit)
        )
        return Options(width, direct, returning, entering, personal, front, repeats)


def next_column(
    train: Sequence[Row], prompts: list[Prompt], *, controls: bool = False
) -> list[Options]:
    """Find the longest supported preceding Collection for each prompt."""
    if not prompts:
        return []
    at = len(prompts[0].words)
    if any(len(p.words) != at for p in prompts):
        raise ValueError("All prompts in a batch must have the same length")
    pending = list(range(len(prompts)))
    done: dict[int, Options] = {}
    for width in range(min(WIDTH, at), -1, -1):
        requests: dict[Words, list[int]] = defaultdict(list)
        for i in pending:
            requests[prompts[i].words[at - width :]].append(i)
        cells: dict[Words, list[Row]] = {key: [] for key in requests}
        for row in train:
            if len(row.words) > at:
                group = cells.get(row.words[at - width : at])
                if group is not None:
                    group.append(row)
        for key, rows in cells.items():
            if len(rows) < MIN_PEOPLE:
                continue
            cell = Alignment(rows, at)
            for index in requests[key]:
                query = prompts[index]
                if cell.pooled.people(query.person) >= MIN_PEOPLE:
                    done[index] = cell.options(query, width, controls=controls)
        pending = [i for i in pending if i not in done]
        if not pending:
            return [done[i] for i in range(len(prompts))]
    raise ValueError("Training has too few speakers at this position")


class Output(NamedTuple):
    """Keep all alternatives for the first position and three free continuations."""

    first: Options
    direct: Words
    ordered: Words
    inferred: Words


def write(
    train: Sequence[Row], prompts: list[Prompt], sides: list[str], guesses: list[str]
) -> list[Output]:
    """Advance from each method's own words, never revealing the next Mass."""
    first = next_column(train, prompts, controls=True)
    built: list[list[Words]] = []
    orders = [("", side, guess) for side, guess in zip(sides, guesses, strict=True)]
    for opts, choices in zip(first, orders, strict=True):
        built.append([(opts.choose(choice),) for choice in choices])
    for _ in range(STEPS - 1):
        targets: list[tuple[int, int]] = []
        batch: list[Prompt] = []
        for i, p in enumerate(prompts):
            for j, tail in enumerate(built[i]):
                if tail[-1] != END:
                    batch.append(Prompt(p.person, p.words + tail))
                    targets.append((i, j))
        for (i, j), options in zip(targets, next_column(train, batch), strict=True):
            built[i][j] += (options.choose(orders[i][j]),)
    return [
        Output(opts, tails[0], tails[1], tails[2])
        for opts, tails in zip(first, built, strict=True)
    ]
