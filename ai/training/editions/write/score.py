"""Score exact recovery, paired gains and new six-position constructions."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from ai.training.corpus.editions.lookup import rows
from ai.training.corpus.editions.overlap import flagged
from ai.training.editions.write.ledger import MAIN, METHODS, new_words, six, trials
from ai.training.editions.write.run import END, WIDE, arguments, text

if TYPE_CHECKING:
    from ai.training.editions.write.ledger import Record
    from ai.training.editions.write.run import Direction, Seq


@dataclass
class Exposure:
    """Use all six training editions for a strict check of exact reuse."""

    seen: set[str] = field(default_factory=set)
    flags: set[int] = field(default_factory=set)
    books: list[str] = field(default_factory=list)

    @classmethod
    def build(cls, split: str, *, words_only: bool) -> Exposure:
        """Keep punctuation and order just as the writer saw them."""
        result = cls()
        result.flags = flagged(split)
        if split == "test":
            result.flags.update(flagged(split, "dev"))
        result.books = [r.ref.book for r in rows(split)]
        for r in rows("train"):
            for raw in r.text.values():
                x = text(raw, words_only=words_only)
                result.seen.update(
                    " ".join(x[i : i + WIDE]) for i in range(len(x) - WIDE + 1)
                )
        return result


def distinct(answer: Seq, rec: Record, exposure: Exposure) -> bool:
    """Exclude even literal matches in either source of the supplied wording."""
    s = " ".join(answer[:WIDE])
    if s in exposure.seen:
        return False
    probe = " " + s + " "
    return all(probe not in " " + " ".join(x) + " " for x in (rec.x, rec.prefix))


def low_overlap(x: Seq, y: Seq) -> bool:
    """Require at most half of the reference lexical positions to appear in x."""
    words = [w for w in y if w[0].isalnum()]
    return 2 * sum(w in x for w in words) <= len(words)


@dataclass
class Score:
    """Summarize the evidence for a single writer."""

    one: int = 0
    word: int = 0
    fresh: int = 0
    stop: int = 0
    stopped: int = 0
    two: int = 0
    three: int = 0
    six: int = 0
    changed: int = 0
    wins: int = 0
    losses: int = 0
    full: int = 0
    hit: bytearray = field(default_factory=bytearray)
    net: Counter[int] = field(default_factory=Counter)

    def add(self, t: Record, answer: Seq, *, letter: bool, unseen: bool) -> None:
        """Score every opening, counting an abstention as a miss."""
        n = len(t.y) - t.q
        v = t.actual
        first = answer[:1] == v[:1]
        self.one += first
        self.word += letter and first
        self.fresh += unseen and first
        self.stop += not n and first
        self.stopped += answer[:1] == (END,)
        self.two += n >= 2 and answer[:2] == v[:2]
        self.three += n >= 3 and answer[:3] == v[:3]
        if n < WIDE:
            return
        if t.q == WIDE:
            self.full += answer == v
        matches = answer[:WIDE] == v[:WIDE]
        self.six += matches
        self.hit.append(matches)
        if answer[:WIDE] != t.strong[:WIDE]:
            self.changed += 1
            if matches:
                self.losses += 1
                self.net[t.row] -= 1
            elif t.strong[:WIDE] == v[:WIDE]:
                self.wins += 1
                self.net[t.row] += 1

    def values(self, books: list[str]) -> tuple[int, ...]:
        """Compare the main writer with this one by nonoverlapping units."""
        totals: Counter[str] = Counter()
        for row, n in self.net.items():
            totals[books[row]] += n
        return (
            self.one,
            self.word,
            self.fresh,
            self.stop,
            self.stopped,
            self.two,
            self.three,
            self.six,
            self.changed,
            self.wins,
            self.losses,
            sum(n > 0 for n in self.net.values()),
            sum(n < 0 for n in self.net.values()),
            sum(n > 0 for n in totals.values()),
            sum(n < 0 for n in totals.values()),
            self.full,
        )


PANELS = (
    "six",
    "at6",
    "low",
    "clear",
    "one_new",
    "two_new",
    "novel",
    "hard",
    "issued",
    "unseen",
    "built",
    "assembled",
)


@dataclass
class Evaluation:
    """Record selection separately from correctness for every comparison."""

    scores: list[Score] = field(default_factory=lambda: [Score() for _ in METHODS])
    panels: dict[str, bytearray] = field(
        default_factory=lambda: {k: bytearray() for k in PANELS}
    )
    one: int = 0
    word: int = 0
    fresh: int = 0
    stop: int = 0
    two: int = 0
    three: int = 0
    last: int = -1
    low: bool = False

    def select(self, t: Record, ex: Exposure) -> None:
        """Select hard cases only for reporting, after all output is recorded."""
        if t.row != self.last:
            self.last = t.row
            self.low = low_overlap(t.x, t.y)
        v = t.actual[:WIDE]
        clear = t.row not in ex.flags
        required = len(new_words(v, t.x, t.prefix))
        novel = distinct(v, t, ex)
        emitted = six(t.strong)
        unseen = emitted and distinct(t.strong, t, ex)
        made = emitted and len(new_words(t.strong[:WIDE], t.x, t.prefix)) >= 2
        selections = (
            True,
            t.q == WIDE,
            self.low,
            clear,
            required > 0,
            required >= 2,
            novel,
            clear and required >= 2 and novel,
            emitted,
            unseen,
            made,
            clear and made and unseen,
        )
        for mask, selected in zip(self.panels.values(), selections, strict=True):
            mask.append(selected)

    def add(self, t: Record, ex: Exposure) -> None:
        """Use the same first, early and late positions for every writer."""
        n = len(t.y) - t.q
        letter = n > 0 and t.y[t.q][0].isalnum()
        fresh = letter and t.y[t.q] not in t.x and t.y[t.q] not in t.prefix
        self.one += 1
        self.word += letter
        self.fresh += fresh
        self.stop += not n
        self.two += n >= 2
        self.three += n >= 3
        if n >= WIDE:
            self.select(t, ex)
        for s, a in zip(self.scores, t.answers, strict=True):
            s.add(t, a, letter=letter, unseen=fresh)

    def report(self, name: str, books: list[str]) -> None:
        """Intersect flags and correctness in bulk. Each byte is one opening."""
        panels = [int.from_bytes(v) for v in self.panels.values()]
        first = panels[0].bit_count()
        print(
            name,
            "available",
            self.one,
            self.word,
            self.fresh,
            self.stop,
            self.one,
            self.two,
            self.three,
            first,
            *([0] * 7),
            panels[1].bit_count(),
            *(p.bit_count() for p in panels[1:]),
            sep="\t",
        )
        for method, s in zip(METHODS, self.scores, strict=True):
            hits = int.from_bytes(s.hit)
            if (
                len(s.hit) != first
                or s.six != hits.bit_count()
                or self.scores[MAIN].six - s.six != s.wins - s.losses
            ):
                raise ValueError("Inconsistent paired scores")
            print(
                name,
                method,
                *s.values(books),
                *((hits & p).bit_count() for p in panels[1:]),
                sep="\t",
                flush=True,
            )


def run(split: str, directions: list[Direction]) -> None:
    """Build reuse tables once and check all requested ledgers."""
    ex = Exposure.build(split, words_only=directions[0].words_only)
    print(
        "pair",
        "method",
        "one",
        "word",
        "fresh",
        "end",
        "issued_end",
        "two",
        "three",
        "six",
        "changed",
        "wins",
        "losses",
        "rows_up",
        "rows_down",
        "books_up",
        "books_down",
        "full",
        *PANELS[1:],
        sep="\t",
    )
    for d in directions:
        table = Evaluation()
        for t in trials(d, split):
            table.add(t, ex)
        table.report(d.name, ex.books)


if __name__ == "__main__":
    run(*arguments(__doc__))
