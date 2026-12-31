"""Store alignments of short Masses to their neighbors in English training articles."""

from __future__ import annotations

import argparse
from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.initials.discover import WORK
from ai.training.initials.scan import examples

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

    from ai.training.initials.scan import Example

LIMIT = 10
PAD = "_"
type Words = tuple[str, ...]


def sign(w: str) -> str:
    """Record only whether the observed first letter was upper, lower or absent."""
    if "A" <= w[0] <= "Z":
        return "U"
    if "a" <= w[0] <= "z":
        return "l"
    return "."


def shapes(words: Sequence[str]) -> str:
    """Align on the last visible position and preserve the previous boundary."""
    return "".join(map(sign, words[-LIMIT:])).rjust(LIMIT, PAD)


def initial(w: str) -> str:
    """Project the first column of a Mass, retaining only the 26 common letters."""
    return w[0].upper() if sign(w) != "." else ""


def positions(words: Sequence[str], x: str) -> str:
    """Keep the final neighbor. Take the closest earlier initial for every letter."""
    if len(x) > len(words) or not x or initial(words[-1]) != x[-1]:
        return ""
    j = -1
    backward = ["1"]
    for char in reversed(x[:-1]):
        j -= 1
        while -j <= min(len(words), LIMIT) and initial(words[j]) != char:
            backward.append("0")
            j -= 1
        if -j > min(len(words), LIMIT):
            return ""
        backward.append("1")
    return "".join(reversed(backward))


def compress(words: Sequence[str], mask: str) -> str:
    """Project exactly the selected first letters into a single spelling."""
    if not mask or len(mask) > len(words):
        return ""
    result = "".join(
        initial(w) for w, b in zip(words[-len(mask) :], mask, strict=True) if b == "1"
    )
    return result if len(result) == mask.count("1") else ""


class Training(NamedTuple):
    """Preserve a training position, including unrelated uppercase spellings."""

    row: int
    column: int
    prior: Words
    word: str
    mask: str
    end: Words

    @classmethod
    def measure(cls, e: Example, answer: str) -> Training:
        """Get a position for every letter, or keep an empty projection."""
        return cls(
            e.row, e.column, e.prior, answer, positions(e.prior, answer), e.later[2:]
        )

    def line(self) -> str:
        """Keep spaces between original word tokens."""
        return "\t".join(
            (
                str(self.row),
                str(self.column),
                " ".join(self.prior),
                self.word,
                self.mask,
                " ".join(self.end),
            )
        )


def observed() -> Iterator[Training]:
    """Read the small subset with a bounded uppercase Mass."""
    with (WORK / "training.tsv").open(encoding="utf-8") as f:
        for line in f:
            row, col, before, w, m, after = line.rstrip("\n").split("\t")
            yield Training(
                int(row), int(col), tuple(before.split()), w, m, tuple(after.split())
            )


def tally() -> None:
    """Keep every opportunity for subsequent comparisons, even when no letters fit."""
    total: Counter[str] = Counter()
    short: Counter[str] = Counter()
    lengths: Counter[tuple[int, int]] = Counter()
    n = 0
    with (WORK / "training.tsv").open("w", encoding="utf-8") as dest:
        for i, e in enumerate(examples("train"), 1):
            if i % 5_000_000 == 0:
                print(i, n, flush=True)
            pattern = shapes(e.prior)
            total[pattern] += 1
            x = e.answer()
            if not x:
                continue
            short[pattern] += 1
            r = Training.measure(e, x)
            dest.write(r.line() + "\n")
            if r.mask and compress(r.prior, r.mask) != x:
                raise ValueError("Incorrect alignment")
            lengths[(len(x), len(r.mask) - len(x) if r.mask else -1)] += 1
            n += 1
    with (WORK / "forms.tsv").open("w", encoding="utf-8") as f:
        for pattern, count in sorted(total.items()):
            f.write(f"{pattern}\t{count}\t{short[pattern]}\n")
    print(total.total(), short.total(), len(total), sorted(lengths.items()))


def changes() -> None:
    """Identify interior spelling positions that contributed a letter."""
    inside: Counter[str] = Counter()
    skip: Counter[str] = Counter()
    used: Counter[str] = Counter()
    for r in observed():
        m = r.mask
        if not m:
            continue
        used[m] += 1
        for w, b in zip(r.prior[1 - len(m) : -1], m[1:-1], strict=True):
            (inside if b == "1" else skip)[w] += 1
    print(used.total(), "matches", used.most_common(25))
    print("omitted", [(w, c, inside[w]) for w, c in skip.most_common(25)])
    print("retained", [(w, c, skip[w]) for w, c in inside.most_common(15)])
    print("repeated omissions", sum(n >= 10 and n > inside[w] for w, n in skip.items()))
    with (WORK / "changes.tsv").open("w", encoding="utf-8") as f:
        for w in sorted(inside.keys() | skip.keys()):
            f.write(f"{w}\t{inside[w]}\t{skip[w]}\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recount", action="store_true")
    if not parser.parse_args().recount:
        tally()
    changes()
