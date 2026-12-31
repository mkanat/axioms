"""Choose recurring Collections for predicting a relation, including shorter controls."""

from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

from ai.training.bridges.tables import PG
from ai.training.lexicon.opposites.discover import Anchor
from ai.training.lexicon.opposites.screen import OUT

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

MINIMUM = 20
TIGHT = 10
RULES = ("joint", "punct", "tight", "first", "second", "prefix", "suffix", "dense")


class Sign(NamedTuple):
    """Support from the two broadest initial additions and the first terminal one."""

    number: int
    anchor: Anchor
    total: int
    initial: int
    other: int
    final: int
    books: int
    more: int
    last: int

    def supports(self, n: int, denominator: int, group: int = 0) -> bool:
        """Require independent book IDs and distinct spelling exchanges."""
        counts = (self.initial, self.other, self.final)
        titles = (self.books, self.more, self.last)
        return (
            counts[group] >= n
            and titles[group] >= n
            and denominator * counts[group] >= self.total
        )

    def broad(self, words: Sequence[str]) -> bool:
        """Require a letter word before the first of the two variable positions."""
        return any(words[i].isalpha() for i in self.anchor.left)

    def codes(
        self, words: Sequence[str], common: tuple[Sign, Sign]
    ) -> tuple[bool, ...]:
        """Compare the full signs with wider and narrower support, and other additions."""
        pre = self.broad(words)
        wide = self.supports(MINIMUM, 3)
        return (
            pre and wide,
            wide,
            pre and self.supports(TIGHT, 2),
            self == common[0],
            self == common[1],
            pre and self.supports(MINIMUM, 3, 1),
            pre and self.supports(MINIMUM, 3, 2),
            pre and self.initial >= MINIMUM and self.books >= MINIMUM,
        )


def signs() -> Iterator[Sign]:
    """Read the labels learned from the book positions alone."""
    with (OUT / "anchors").open() as a, (OUT / "book_support").open() as b:
        for line, more in zip(a, b, strict=True):
            i, count, other, final, total, length, *projection = map(int, line.split())
            key, x, y, z = map(int, more.split())
            if (
                key != i
                or not 0 <= length <= 2
                or not length < len(projection) <= length + 5
            ):
                raise ValueError("Invalid anchor")
            anchor = Anchor(tuple(projection[:length]), tuple(projection[length:]))
            yield Sign(i, anchor, total, count, other, final, x, y, z)


def frequent(values: Sequence[Sign]) -> tuple[Sign, Sign]:
    """Return the two most common single-word intervals by distinct base count."""
    choices = [s for s in values if not s.anchor.left and len(s.anchor.gap) == 1]
    choices.sort(key=lambda x: (-x.initial, x.number))
    return choices[0], choices[1]


def write() -> None:
    """Export the position rules in one small table."""
    words = (PG / "index" / "words").read_text().splitlines()
    (OUT / "alpha").write_bytes(bytes(w.isalpha() for w in words))
    candidates = list(signs())
    common = frequent(candidates)
    sizes = dict.fromkeys(RULES, 0)
    with (OUT / "rules").open("w") as f:
        for sign in candidates:
            flags = sign.codes(words, common)
            if not any(flags):
                continue
            for key, flag in zip(RULES, flags, strict=True):
                sizes[key] += flag
            if flags[0] or flags[3] or flags[4]:
                print(sign.anchor.display(words), sign.initial, sign.books, sign.total)
            mask = sum(1 << i for i, v in enumerate(flags) if v)
            k = sign.anchor
            print(sign.number, mask, len(k.left), len(k.gap), *k.left, *k.gap, file=f)
    print(sizes)


if __name__ == "__main__":
    write()
