"""Enumerate each eligible cut and its other articles, independently of the main reader."""

from __future__ import annotations

from collections import Counter
from itertools import chain
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator, Sequence

type Words = tuple[int, ...]
END = 0
SILENCE = 2**32 - 1


class Literal(NamedTuple):
    """The longest exact width and its two kinds of answer."""

    width: int
    column: Words
    whole: Words


class Training:
    """Use paragraph text alone to recover the two literal controls and overlap."""

    def __init__(self, rows: Iterable[Words]) -> None:
        """Keep all writing positions in ordinary corpus order."""
        self.data = tuple(
            chain(chain.from_iterable((END, *row) for row in rows), (END,))
        )
        self.positions: dict[int, list[int]] = {}
        self.pairs: dict[Words, list[int]] = {}
        self.cache: dict[Words, Literal] = {}
        for i, word in enumerate(self.data):
            if word:
                self.positions.setdefault(word, []).append(i)

    def has(self, words: Words) -> bool:
        """Match every position in one contiguous training occurrence."""
        if not words or END in words:
            raise ValueError("Expected ordinary Masses")
        j = min(range(len(words)), key=lambda n: len(self.positions.get(words[n], ())))
        return any(
            i >= j and self.data[i - j : i - j + len(words)] == words
            for i in self.positions.get(words[j], ())
        )

    def clear(self, words: Words) -> bool:
        """Check the complete paragraph up to 32 and every longer paragraph's windows."""
        return not any(
            self.has(words[i : i + 32]) for i in range(max(1, len(words) - 31))
        )

    def following(self, site: int) -> Words:
        """Read six places after an observed word, including at most one End."""
        reply = self.data[site + 1 : site + 7]
        if END not in reply:
            return reply
        n = reply.index(END)
        return (*reply[:n], *((END,) * (6 - n)))

    def sites(self, prefix: Words) -> tuple[Words, Sequence[int]]:
        """Extend left while a nonempty set of matching occurrences remains."""
        final = prefix[-1]
        current = self.positions.get(final)
        if not current:
            return (), ()
        if len(prefix) == 1:
            return (final,), current
        tail = prefix[-2:]
        if tail not in self.pairs:
            self.pairs[tail] = [i for i in current if self.data[i - 1] == tail[0]]
        if not (positions := self.pairs[tail]):
            return (final,), current
        width = 2
        for older in reversed(prefix[:-2]):
            remaining = [i for i in positions if self.data[i - width] == older]
            if not remaining:
                break
            positions = remaining
            width += 1
        return prefix[-width:], positions

    def vote(self, prefix: Words) -> Literal:
        """In a tie Counter retains the first occurrence in training order."""
        ending, sites = self.sites(prefix)
        if not ending:
            return Literal(0, (SILENCE,), (SILENCE,) * 6)
        if ending not in self.cache:
            first = Counter(self.data[i + 1] for i in sites)
            whole = Counter(self.following(i) for i in sites)
            self.cache[ending] = Literal(
                len(ending), (first.most_common(1)[0][0],), whole.most_common(1)[0][0]
            )
        return self.cache[ending]


class Paragraph(NamedTuple):
    """An ordered held-out row with its first request number."""

    page: int
    start: int
    words: Words
    clear: bool


class Cut(NamedTuple):
    """The number used counts visible positions within this paragraph."""

    row: Paragraph
    used: int

    @property
    def number(self) -> int:
        """Requests are consecutive across paragraphs."""
        return self.row.start + self.used - 1

    def context(self, *, five: bool) -> Words:
        """Exclude any unavailable five-position context."""
        if five and self.used < 5:
            return ()
        return self.row.words[(self.used - 5 if five else 0) : self.used]

    def reply(self, horizon: int) -> Words:
        """One includes a boundary. Six requires six remaining words."""
        reply = self.row.words[self.used : self.used + horizon]
        if len(reply) == horizon:
            return reply
        return (END,) if horizon == 1 else ()

    def control(self, horizon: int) -> int:
        """Choose the nearest eligible displaced occurrence. Zero denotes none."""
        current = self.context(five=True)
        last = len(self.row.words)
        for gap in range(11, 33):
            for used in (self.used - gap, self.used + gap):
                if used < 5 or used > last or self.row.words[used - 1] != current[-1]:
                    continue
                other = Cut(self.row, used)
                if other.context(five=True) != current and other.reply(horizon):
                    return other.number + 1
        return 0


class Trial(NamedTuple):
    """Responses on one change filed before the witness check."""

    cut: Cut
    literal: Literal
    proposed: Words


class View(NamedTuple):
    """Independently evaluate the two horizons and the two visible contexts."""

    horizon: int
    five: bool

    def old(self, trial: Trial) -> Words:
        """Use the first column or the whole continuation."""
        return trial.literal.column if self.horizon == 1 else trial.literal.whole

    def support(self, trial: Trial, matches: Iterable[Cut]) -> tuple[int, ...]:
        """Count articles, distinct replies and the earliest individual examples."""
        different = [other for other in matches if other.row.page != trial.cut.row.page]
        authors = {w.row.page for w in different}
        replies = {w.reply(self.horizon) for w in different}

        def observe(value: Words) -> tuple[int, int]:
            contributors = [w for w in different if w.reply(self.horizon) == value]
            return (
                len({w.row.page for w in contributors}),
                contributors[0].number + 1 if contributors else 0,
            )

        local, _ = observe(trial.cut.reply(self.horizon))
        old, first_old = observe(self.old(trial))
        new, first_new = observe(trial.proposed)
        earliest = different[0].number + 1 if different else 0
        control = different[0].control(self.horizon) if different and self.five else 0
        return (
            len(authors),
            len(replies),
            local,
            old,
            new,
            earliest,
            control,
            first_old,
            first_new,
        )

    def evaluate(
        self, rows: Sequence[Paragraph], trials: Sequence[Trial], letters: set[int]
    ) -> Iterator[tuple[int, ...]]:
        """Index every matching author position, including cuts without an offer."""
        index: dict[Words, list[Cut]] = {
            trial.cut.context(five=self.five): [] for trial in trials
        }
        for row in rows:
            for used in range(1, len(row.words) + 1):
                cut = Cut(row, used)
                key = cut.context(five=self.five)
                if key in index and cut.reply(self.horizon):
                    index[key].append(cut)

        seen: set[int] = set()
        missed: set[int] = set()
        for trial in trials:
            cut = trial.cut
            key = cut.context(five=self.five)
            old = self.old(trial)
            new = trial.proposed
            if not key or old == new:
                continue
            page = cut.row.page
            initial = page not in seen
            seen.add(page)
            author = cut.reply(self.horizon)
            if not author:
                continue
            first_miss = page not in missed and author not in {old, new}
            if first_miss:
                missed.add(page)
            fields = (
                initial,
                trial.literal.width < len(key),
                letters.issuperset((*author, *old, *new)),
                author == old,
                author == new,
                cut.row.clear,
                first_miss,
            )
            flags = sum(int(active) << bit for bit, active in enumerate(fields))
            matches = index[key]
            clear = (
                self.support(trial, (m for m in matches if m.row.clear))
                if cut.row.clear
                else (0,) * 9
            )
            yield cut.number, page, flags, *self.support(trial, matches), *clear
