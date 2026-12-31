"""Inspect whole continuations for genuinely new wording at the common six-token cut."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from typing import TYPE_CHECKING

from ai.training.corpus.editions.overlap import flagged
from ai.training.editions.write.ledger import COLUMNS, METHODS, new_words, read_line
from ai.training.editions.write.run import WIDE, arguments
from ai.training.editions.write.start import starts

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.editions.write.ledger import Record
    from ai.training.editions.write.run import Direction


def openings(d: Direction, split: str) -> Iterator[Record]:
    """Read and verify only the original requests allowed to reach End."""
    with (
        (d.folder / f"{split}.tsv").open(encoding="utf-8") as recorded,
        (d.folder / f"{split}.requests").open(encoding="utf-8") as supplied,
    ):
        if tuple(next(recorded).split()) != COLUMNS:
            raise ValueError("Unexpected columns")
        pending = zip(supplied, recorded, strict=True)
        for i, (x, y) in enumerate(d.examples(split)):
            for k in range(1, len(y) + 1):
                p, q = next(pending)
                if k == WIDE and len(y) >= 2 * WIDE:
                    yield read_line((i, x, y, k), q, p)
        if next(pending, None) is not None:
            raise ValueError("Extra request")


@dataclass
class Subset:
    """Selections for which to count exact recoveries."""

    all: int = 0
    new: int = 0
    two: int = 0
    long: int = 0
    long_new: int = 0
    long_two: int = 0
    clear: int = 0
    clear_two: int = 0
    clear_long_two: int = 0

    def add(self, n: int, fresh: int, *, clear: bool) -> None:
        """Count six versus twelve actual tokens, excluding End."""
        more = n >= 2 * WIDE
        self.all += 1
        self.new += fresh > 0
        self.two += fresh >= 2
        self.long += more
        self.long_new += more and fresh > 0
        self.long_two += more and fresh >= 2
        self.clear += clear
        self.clear_two += clear and fresh >= 2
        self.clear_long_two += clear and more and fresh >= 2


def compare(d: Direction, split: str, exclude: set[int]) -> None:
    """Compare supplying a true opening with generating it from the source alone."""
    if d.step != 1 or d.words_only:
        raise ValueError("Expected unabridged passages")
    scores = {name: Subset() for name in ("available", *METHODS)}
    gains: Counter[str] = Counter()
    losses: Counter[str] = Counter()
    zero = (q for q in starts(d, split) if len(q.y) >= 2 * WIDE)
    for t, q in zip(openings(d, split), zero, strict=True):
        if t.row != q.row or t.y != q.y or t.x != q.x:
            raise ValueError("Mismatched requests")
        fresh = len(new_words(t.actual, t.x, t.prefix))
        n = len(t.actual) - 1
        scores["available"].add(n, fresh, clear=t.row not in exclude)
        for m, a, b in zip(METHODS, t.answers, q.answers, strict=True):
            hit = a == t.actual
            other = b[WIDE:] == t.actual
            if hit:
                scores[m].add(n, fresh, clear=t.row not in exclude)
            gains[m] += hit and not other
            losses[m] += other and not hit
    for m, value in scores.items():
        print(
            d.name, m, *vars(value).values(), gains[m], losses[m], sep="\t", flush=True
        )


def run(split: str, requested: list[Direction]) -> None:
    """Tabulate complete endings and the directional effect of an opening."""
    exclude = flagged(split)
    if split == "test":
        exclude.update(flagged(split, "dev"))
    print("direction", "method", *vars(Subset()), "with_only", "without_only", sep="\t")
    for job in requested:
        compare(job, split, exclude)


if __name__ == "__main__":
    run(*arguments(__doc__))
