"""Locate the outer movement when an opening can itself contain a movement."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING, override

from ai.training.questions.challenge import Challenge
from ai.training.questions.discover import MIN_MOVE, PREFIX, VARIANTS, rows
from ai.training.questions.run import MIN_LETTERS, Edit, Transfer

if TYPE_CHECKING:
    from ai.training.questions.panel import Words


def locations(words: Words, mobile: set[str]) -> list[int]:
    """Require a following Mass, as in the original alignments."""
    return [i for i, word in enumerate(words[:-1]) if word in mobile]


class Interior:
    """Count distinct opening Collections which admit an intervening movement."""

    def __init__(self, transfer: Transfer) -> None:
        """Use only positions of previously observed movers."""
        book = transfer.table
        known: set[Words] = set()
        short: dict[str, set[Words]] = defaultdict(set)
        long: dict[str, set[Words]] = defaultdict(set)
        self.right: Counter[tuple[str, str]] = Counter()
        for words, _ in rows(".", book.folder.name):
            ix = locations(words, book.mobile)
            for i in ix:
                self.right[(words[i], words[i + 1])] += 1
                if 2 <= i <= PREFIX:
                    known.add(words[:i])
            if not ix or words[:1] in book.openings:
                continue
            p = ix[0] - 1
            if 2 <= p <= PREFIX:
                k = words[p]
                short[k].add(words[:p])
                if len(ix) > 1 and ix[1] - ix[0] > 1:
                    long[k].add(words[:p])
        changed = set(transfer.match).union(y for _, y in transfer.inverse)
        self.signs: set[str] = set()
        self.evidence: dict[str, tuple[int, int]] = {}
        for k in sorted(short):
            base = len(short[k].intersection(known))
            with_gap = len(long[k].intersection(known))
            self.evidence[k] = (with_gap, base)
            if 2 * with_gap > base and with_gap >= MIN_MOVE:
                selected = k not in changed and with_gap >= MIN_LETTERS
                print("Interior", k, with_gap, base, "admit", selected)
                if selected:
                    self.signs.add(k)

    def inside(self, words: Words, ix: list[int]) -> bool:
        """Recognize a learned start of an inserted Collection before a mover."""
        return bool(ix and self.signs.intersection(words[2 : ix[0]]))

    def nested(self, words: Words, ix: list[int]) -> bool:
        """Look for a second mover after at least one intervening Mass."""
        return len(ix) > 1 and ix[1] - ix[0] > 1 and self.inside(words, ix)


class Extension(Transfer):
    """Try aligning on a second mover or on the two edges of a Collection."""

    def __init__(self, base: Transfer, witness: Interior, variant: str) -> None:
        """Retain the same spelling checks as in the preceding experiment."""
        super().__init__(base.table, extra="again")
        self.match = base.match
        self.inverse = base.inverse
        self.interior = witness
        self.variant = variant
        self.spans = {(a[0], a[-1]) for a in self.table.starts if len(a) > 1}

    @override
    def joined(self, word: str, following: str) -> Edit | None:
        """Require the same final letters, favoring attested following words."""
        old = super().joined(word, following)
        if not old:
            return None
        total = self.join.get(old.x, Counter())
        local = self.located.get((old.x, following), Counter())
        candidates = sorted(h for h in total if h.endswith(old.x[1:]))
        if not candidates:
            return old
        chosen = max(
            candidates,
            key=lambda h: (local[h] > 0 and self.variant != "pooled", total[h]),
        )
        return Edit(old.x, chosen, "")

    @override
    def cut(self, words: Words, mode: str, *, ask: bool) -> int:
        """Choose a movement inside or outside an inserted Collection."""
        if ask:
            ix = locations(words, self.table.mobile)
            if ix and ix[0] and self.variant == "earliest":
                return ix[0]
            if ix and ix[0] and self.variant == "last":
                return ix[-1]
            if (
                self.variant == "inside"
                or (self.variant == "limited" and words[:1] not in self.table.openings)
            ) and self.interior.nested(words, ix):
                return ix[1]
        return super().cut(words, mode, ask=ask)

    @override
    def placement(self, h: str, rest: Words, mode: str, /) -> int:
        """Compare possible locations where a moved Mass can return."""
        if self.variant not in {"edges", "right", "inside", "limited"}:
            return super().placement(h, rest, mode)
        ix = locations(rest, self.table.mobile)
        inside = (
            (
                self.variant == "inside"
                or (self.variant == "limited" and rest[:1] not in self.table.openings)
            )
            and self.interior.inside(rest, ix)
            and ix[0] + 2 < len(rest)
        )
        if not inside and (
            rest[:1] in self.table.openings or not self.table.usage[rest[0]]
        ):
            return super().placement(h, rest, mode)
        options = []
        for i in range(ix[0] + 2 if inside else 1, len(rest)):
            right = rest[i]
            uses = self.table.usage[right]
            after = self.table.after[right]
            nearby = self.interior.right[(h, right)]
            specific = nearby / uses if inside and uses and nearby >= MIN_MOVE else 0
            observed = after / uses if uses and after >= MIN_MOVE else 0
            interval = (
                (rest[0], rest[i - 1]) in self.spans
                if i > 1
                else rest[:1] in self.table.starts
            )
            edge = interval and self.variant != "right" and not inside
            change = h in self.table.ends and bool(
                self.inverse.get((h, right)) or self.extend(h, right)
            )
            options.append((change, edge, specific, observed, -i))
        return -max(options)[-1]


if __name__ == "__main__":
    initial = set[str]()
    for source in VARIANTS:
        print(source)
        trial = Interior(Challenge(source).checked)
        if source == "full":
            initial = trial.signs
        for k in sorted(initial):
            print(source, k, *trial.evidence.get(k, (0, 0)), k in trial.signs)
