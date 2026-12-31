"""Compare description writers directly from the reconstructed alternatives."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from ai.training.descriptions.write.verify.positions import Proposal, Words


class Answer(NamedTuple):
    """A completed reply distinguishes an immediate End from a missing vote."""

    state: str
    words: Words


class Present(NamedTuple):
    """One complete training description wholly inside the prompt."""

    words: Words
    n: int
    first: int


def piece(words: Words, k: int) -> int:
    """Treat End as a candidate at each position after the last word."""
    return words[k] if k < len(words) else 0


def winner(names: list[Words]) -> Words:
    """One vote per page, in alignment order for ties."""
    return Counter(names).most_common(1)[0][0]


def nearest(
    options: list[Words], given: Words, fallback: Answer, *, reopen: bool = False
) -> Answer:
    """Choose by column, with either the complete left side or just its last position."""
    i = len(given)
    words = given
    while True:
        if reopen and words:
            group = [
                text for text in options if piece(text, len(words) - 1) == words[-1]
            ]
        else:
            group = [text for text in options if text[: len(words)] == words]
        if not group:
            if len(words) > i:
                raise ValueError("Lost all supporters of a proposed prefix")
            return fallback
        mass = Counter(piece(text, len(words)) for text in group).most_common(1)[0][0]
        if not mass:
            return Answer("end", words[i:])
        if reopen and len(words) - i == 48:
            return Answer("limit", words[i:])
        words = (*words, mass)


def corroborated(proposals: list[Proposal], target: Words) -> bool:
    """Find a second use of the same placement with a different original."""
    witnesses: dict[tuple[int, int, int], set[Words]] = defaultdict(set)
    for p in proposals:
        if p.new != target:
            continue
        offset = 0
        for m in p.steps:
            witnesses[(m.x, m.w, m.d + offset)].add(p.raw[m.d : m.d + m.v])
            offset += m.w - m.v
    return any(len(variants) > 1 for variants in witnesses.values())


class Decisions:
    """Evaluate each opening anew. All physical word statistics were checked first."""

    def __init__(
        self,
        paragraph: Words,
        rows: list[Proposal],
        observed: memoryview[int],
        frequency: memoryview[int],
        present: list[Present],
    ) -> None:
        """Precompute admissible words in the observed paragraph only."""
        self.any = rows
        self.wide = [p for p in rows if p.source.width == rows[0].source.width]
        self.extra = [p for p in self.wide if p.source.extra == rows[0].source.extra]
        self.present = present
        self.frequency = frequency
        self.flags: dict[int, tuple[bool, bool]] = {}
        for p in self.wide:
            short = longer = True
            for word in set(p.new) - set(paragraph):
                a, b, both = observed[word * 3 : word * 3 + 3]
                short &= both * 2 <= b
                longer &= both * 2 <= a
            self.flags[p.source.page] = (short, longer)

    def answer(
        self, given: Words, literal: Answer, column: Answer
    ) -> dict[str, Answer]:
        """Restrict alternatives to a supplied prefix or start with no description."""

        def match(rows: list[Proposal], label: str) -> list[Words]:
            return [
                p.answers[label]
                for p in rows
                if p.answers[label][: len(given)] == given
            ]

        def decide(pool: list[Words]) -> Answer:
            if not pool:
                return literal
            return Answer("end", winner(pool)[len(given) :])

        def in_both(direction: int) -> Answer:
            eligible = [p for p in self.wide if self.flags[p.source.page][direction]]
            return decide(match(eligible, "repeated") or fresh)

        names = [s for s in self.present if s.words[: len(given)] == given]
        unaltered = match(self.wide, "shared")
        fresh = match(self.wide, "repeated")
        out = {
            "literal": literal,
            "literal_column": column,
            "longest": literal,
            "popular": literal,
            "shared": decide(unaltered),
            "repeated": decide(fresh),
            "reciprocal": decide(match(self.wide, "reciprocal")),
            "consistent": in_both(0),
            "shared_column": nearest(unaltered, given, column),
            "moved_column": nearest(fresh, given, column),
            "reopen": nearest([p.new for p in self.wide], given, literal, reopen=True),
            "wider": decide(match(self.any, "repeated")),
        }
        if names:
            long = max(names, key=lambda x: (len(x.words), x.n, -x.first))
            popular = max(names, key=lambda x: (x.n, len(x.words), -x.first))
            out["longest"] = Answer("end", long.words[len(given) :])
            out["popular"] = Answer("end", popular.words[len(given) :])
        if given:
            return out
        out["shared_extra"] = decide(match(self.extra, "shared"))
        out["extra"] = decide(match(self.extra, "repeated"))
        out["shared_wider"] = decide(match(self.any, "shared"))
        out["reopen_raw"] = nearest(unaltered, (), literal, reopen=True)
        out["inverse"] = in_both(1)
        for label in ("less", "more", "both", "equal", "first", "shift"):
            out[label] = decide(match(self.wide, label))
        out["confirmed"] = (
            out["repeated"]
            if corroborated(self.wide, out["repeated"].words)
            else out["shared"]
        )
        for label in ("closest", "individual", "frequency", "donor", "later"):
            out[label] = literal
        if self.wide:
            top = max(self.wide, key=lambda p: self.frequency[p.source.page])
            out["closest"] = Answer("end", unaltered[0])
            out["individual"] = Answer("end", fresh[0])
            out["frequency"] = Answer("end", top.raw)
            out["donor"] = Answer("end", unaltered[fresh.index(winner(fresh))])
            out["later"] = Answer("end", fresh[unaltered.index(winner(unaltered))])
        return out
