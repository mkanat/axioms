"""Use the transferred occurrences as new origins to choose among intervals."""

from __future__ import annotations

import argparse
from itertools import chain
from typing import TYPE_CHECKING, NamedTuple

from ai.training.parallel.articles.origins import END, OUT, SUFFIX, prompts
from ai.training.parallel.articles.positions import count, query, verify
from ai.training.parallel.articles.propose import parts, slots

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.parallel.align import Row
    from ai.training.parallel.articles.origins import Prompt
    from ai.training.parallel.articles.positions import Cells, Key
    from ai.training.parallel.articles.propose import Slot


class Frame(NamedTuple):
    """Keep both neighboring positions separate and include End once."""

    left: Row
    right: Row

    def reverse(self) -> Frame:
        """Reverse the neighboring positions while keeping the proposed spelling."""
        return Frame(self.right[::-1], self.left[::-1])

    def terms(self, y: Row) -> tuple[Row, ...]:
        """Take each directed placement individually and the joined ones together."""
        a, b = self.left, self.right
        return (
            a[-1:] + y if a else (),
            y + b[:1] if b else (),
            a[-2:] + y if len(a) >= 2 else (),
            a[-1:] + y + b[:1] if a and b else (),
            y + b[:2] if len(b) >= 2 else (),
        )

    def measure(self, y: Row, omit: Row, table: Cells) -> tuple[int, ...]:
        """Count only observations outside rows containing the same final triple."""
        return tuple(table[query(omit, x)] if x else 0 for x in self.terms(y))


def frame(
    q: Prompt, changes: tuple[Slot, ...], values: tuple[Row, ...], i: int
) -> Frame:
    """Take the neighbors in the recomposed paragraph or its unchanged source."""
    fields = tuple(parts(q, changes, values))
    left = q.start + tuple(chain.from_iterable(fields[: 2 * i + 1]))
    right = (*tuple(chain.from_iterable(fields[2 * i + 2 :])), END)
    return Frame(left[-2:], right[:2])


def prior(changes: tuple[Slot, ...]) -> tuple[Row, ...]:
    """Transfer complete intervals only, even where shorter spellings compete."""
    return tuple(s.new if s.width == len(s.old) else s.source() for s in changes)


def options(s: Slot) -> tuple[Row, ...]:
    """Let the direct interval compete with the one inferred from positions."""
    baseline = s.new if s.width == len(s.old) else s.source()
    return tuple(dict.fromkeys((baseline, *s.candidates())))


def requests(q: Prompt) -> Iterator[Key]:
    """Ask about all alternatives in the original and transferred positions."""
    omit = q.start[-SUFFIX:]
    changes = slots(q)
    unchanged = tuple(s.source() for s in changes)
    base = prior(changes)
    for i, s in enumerate(changes):
        before = frame(q, changes, unchanged, i)
        after = frame(q, changes, base, i)
        for f in (after, before, after.reverse()):
            for y in (*options(s), s.source()):
                for x in f.terms(y):
                    if x:
                        yield query(omit, x)


def prepare(split: str) -> None:
    """Keep the positions after a change in slots separate from the test answers."""
    folder = OUT / f"{split}.external"
    count(folder, (key for q in prompts(split) for key in requests(q)))
    verify(folder)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--split", default="dev", choices=["dev", "test"])
    prepare(cli.parse_args().split)
