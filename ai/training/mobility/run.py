"""Complete one blank with the observed sets of positions in Similarity from Symbols."""

from __future__ import annotations

import argparse
import random
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from statistics import median
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

START = "<Start>"
END = "<End>"
HEADER = "origins\tN\tempty_col\texact\tmedian\tone\tone_hit\tretained\tcredit\tbest\tbest_hit\tbest_credit"


class Matrix:
    """Look up {A such that distance is in M(A, origin)} using training rows."""

    def __init__(self, sentences: Iterable[list[str]]):
        """Index positions of each Mass. Pack sets of possible words as integer bits."""
        self.frequency = Counter[str]()
        self.occurrences: dict[str, list[tuple[list[str], int]]] = defaultdict(list)
        for words in sentences:
            sentence = [START, *words, END]
            self.frequency.update(word for word in words if word.isalpha())
            for i, word in enumerate(sentence):
                self.occurrences[word].append((sentence, i))
        self.bits = {word: i for i, word in enumerate(self.frequency)}
        self.cache: dict[tuple[str, int], int] = {}

    def at(self, origin: str, distance: int) -> int:
        """Union the alphabetic Masses at a signed offset over all aligned sentences."""
        key = origin, distance
        if key in self.cache:
            return self.cache[key]
        result = bytearray((len(self.bits) + 7) // 8)
        occurrences = self.occurrences.get(origin, [])
        for row, j in occurrences:
            i = j + distance
            if 0 <= i < len(row) and (bit := self.bits.get(row[i])) is not None:
                result[bit // 8] |= 1 << (bit % 8)
        mask = int.from_bytes(result, "little")
        # Avoid keeping a vocabulary-sized bitmap for every rare origin and offset.
        if len(occurrences) >= 32:
            self.cache[key] = mask
        return mask


def complete(columns: list[int]) -> tuple[int, int]:
    """Return the strict intersection and all candidates satisfying most columns."""
    # After each origin, level k holds words matching at least k + 1 columns.
    # Update backwards so each origin contributes at most once per word.
    levels: list[int] = []
    for words in columns:
        levels.append(0)
        for k in range(len(levels) - 1, 0, -1):
            levels[k] |= levels[k - 1] & words
        levels[0] |= words
    return levels[-1], next((level for level in reversed(levels) if level), 0)


def conditions(
    matrix: Matrix, row: list[str], blank: int
) -> Iterator[tuple[str, list[int]]]:
    """Change the origins and the direction control, keeping the same blank."""
    signed = {
        blank - i: matrix.at(word, blank - i)
        for i, word in enumerate(row)
        if i != blank
    }
    left, right = signed[1], signed[-1]
    reversed_pair = [matrix.at(row[blank - 1], -1), matrix.at(row[blank + 1], 1)]
    edges = [matrix.at(START, blank + 1), matrix.at(END, blank - len(row))]
    yield "left", [left]
    yield "right", [right]
    yield "adjacent", [left, right]
    yield "reversed", reversed_pair
    unsigned = [left | reversed_pair[0], right | reversed_pair[1]]
    yield "unsigned", unsigned
    yield "unsigned+edges", [*unsigned, *edges]
    yield "edges", edges
    yield "adjacent+edges", [left, right, *edges]
    for radius in (2, 4, 8):
        yield f"radius{radius}", [v for d, v in signed.items() if abs(d) <= radius]
    yield "all", list(signed.values())
    yield "all+edges", [*signed.values(), *edges]
    if 4 in signed and -4 in signed:
        for distance in (1, 2, 4):
            yield f"pair{distance}", [signed[distance], signed[-distance]]


@dataclass
class Results:
    """Count outcomes of both rules, including misses on unseen answers."""

    total: int = 0
    empty_column: int = 0
    sizes: list[int] = field(default_factory=list)
    unique_hits: int = 0
    retained: int = 0
    credits: list[float] = field(default_factory=list)
    best_covered: int = 0
    best_retained: int = 0
    best_credit: float = 0

    def add(self, columns: list[int], strict: int, best: int, original: int) -> None:
        """Split one unit of credit equally across every tied word."""
        self.total += 1
        self.empty_column += 0 in columns
        if strict:
            self.sizes.append(strict.bit_count())
        if original & strict:
            self.unique_hits += strict.bit_count() == 1
            self.retained += 1
        self.credits.append(1 / strict.bit_count() if original & strict else 0)
        self.best_covered += bool(best)
        if original & best:
            self.best_retained += 1
            self.best_credit += 1 / best.bit_count()

    def combine(self, other: Results) -> None:
        """Combine disjoint groups, preserving ties and individual set sizes."""
        self.total += other.total
        self.empty_column += other.empty_column
        self.sizes.extend(other.sizes)
        self.unique_hits += other.unique_hits
        self.retained += other.retained
        self.credits.extend(other.credits)
        self.best_covered += other.best_covered
        self.best_retained += other.best_retained
        self.best_credit += other.best_credit

    def report(self, name: str) -> None:
        """Print counts, median nonempty intersection size and mean credits."""
        print(
            name,
            self.total,
            self.empty_column,
            len(self.sizes),
            median(self.sizes) if self.sizes else "-",
            self.sizes.count(1),
            self.unique_hits,
            self.retained,
            f"{sum(self.credits) / self.total:.4%}",
            self.best_covered,
            self.best_retained,
            f"{self.best_credit / self.total:.4%}",
            sep="\t",
        )


def train(
    path: Path, stride: int, *, shuffle: bool, exact_case: bool = False
) -> Iterator[list[str]]:
    """Take nested samples. For the order control, permute each training row."""
    rng = random.Random(42)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - Repeatable experiment.
    with path.open(encoding="utf-8") as source:
        for i, line in enumerate(source):
            if i % stride == 0:
                words = line.split() if exact_case else line.casefold().split()
                if shuffle:
                    rng.shuffle(words)
                yield words


def cases(
    path: Path, *, exact_case: bool = False
) -> Iterator[tuple[list[str], int, str]]:
    """Hide each original from the procedures selecting completions."""
    with path.open(encoding="utf-8") as source:
        for line in source:
            _, _, index, text = line.split("\t")
            row = text.split() if exact_case else text.casefold().split()
            blank = int(index)
            target, row[blank] = row[blank], ""
            yield row, blank, target


def evaluate(directory: Path, split: str, stride: int, *, shuffle: bool) -> list[float]:
    """Evaluate all eligible blanks in a split, always hiding the original Mass."""
    matrix = Matrix(train(directory / "train.txt", stride, shuffle=shuffle))
    frequency = matrix.frequency
    common, _ = frequency.most_common(1)[0]
    counts: dict[str, Results] = defaultdict(Results)
    unseen = common_hits = 0
    for row, blank, target in cases(directory / f"{split}.tsv"):
        unseen += target not in frequency
        common_hits += target == common
        original = 1 << matrix.bits[target] if target in matrix.bits else 0
        for name, columns in conditions(matrix, row, blank):
            strict, best = complete(columns)
            counts[name].add(columns, strict, best, original)
            if name in {"adjacent", "radius2", "all"}:
                n = frequency[target]
                band = next(k for k in (1000, 100, 10, 1, 0) if n >= k)
                counts[f"{name}/{band}"].add(columns, strict, best, original)
    print(
        directory.name,
        split,
        f"1/{stride}",
        f"{shuffle=}",
        f"alphabetic_tokens={frequency.total()}",
        f"types={len(frequency)}",
        f"{unseen=}",
        f"{common=}",
        f"{common_hits=}",
    )
    print(HEADER)
    for label, result in counts.items():
        result.report(label)
    return counts["adjacent"].credits


def growth(before: list[float], after: list[float]) -> None:
    """More rows can add the original or dilute existing matches with alternatives."""
    gained = diluted = 0.0
    for old, new in zip(before, after, strict=True):
        if not old:
            gained += new
        elif 0 < new <= old:
            diluted += old - new
        else:
            raise AssertionError("Adjacent columns did not grow monotonically")
    print(
        f"Adjacent gain from new matches {gained / len(after):.4%}",
        f"loss from larger ties {diluted / len(after):.4%}",
    )


def merge(mask: int, canonical: list[int]) -> int:
    """Collapse case variants only after enforcing all positional requirements."""
    folded = 0
    while mask:
        bit = mask & -mask
        folded |= 1 << canonical[bit.bit_length() - 1]
        mask ^= bit
    return folded


def preserve_case(directory: Path, split: str) -> None:
    """Require one spelling to satisfy all matches. Score the same folded goal."""
    matrix = Matrix(train(directory / "train.txt", 1, shuffle=False, exact_case=True))
    folded = {w.casefold(): i for w, i in matrix.bits.items()}
    canonical = [folded[w.casefold()] for w in matrix.bits]
    scores = {name: Results() for name in ("adjacent", "radius2", "radius4", "all")}
    for row, blank, target in cases(directory / f"{split}.tsv", exact_case=True):
        word = target.casefold()
        original = 1 << folded[word] if word in folded else 0
        for name, columns in conditions(matrix, row, blank):
            if name in scores:
                strict, best = complete(columns)
                scores[name].add(
                    columns, merge(strict, canonical), merge(best, canonical), original
                )
    print(directory.name, split, "exact case at alignment")
    print(HEADER)
    for label, result in scores.items():
        result.report(label)


def explain(directory: Path, prompt: str, *, exact_case: bool) -> None:
    """Show small answer sets for a space-tokenized fragment."""
    words = prompt.split() if exact_case else prompt.casefold().split()
    if words.count("___") != 1 or "___" not in words[1:-1]:
        raise ValueError("Give one internal ___ separated from the other tokens.")
    matrix = Matrix(
        train(directory / "train.txt", 1, shuffle=False, exact_case=exact_case)
    )
    for name, columns in conditions(matrix, words, words.index("___")):
        if name in {"adjacent", "radius2", "radius4", "all"}:
            strict, best = complete(columns)
            for label, mask in (("strict", strict), ("relaxed", best)):
                matches = (
                    sorted(w for w, i in matrix.bits.items() if mask & (1 << i))
                    if mask.bit_count() <= 12
                    else []
                )
                print(name, label, mask.bit_count(), *matches)


def main() -> None:
    """Run one split of the corpus and optional training controls."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus", choices=("brown", "books"), default="brown")
    parser.add_argument("--split", choices=("dev", "test"), default="dev")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--controls", action="store_true")
    modes.add_argument("--exact-case", action="store_true")
    parser.add_argument("--prompt", help="Space-separated text with one internal ___")
    options = parser.parse_args()
    directory = Path("tmp/symbols") / options.corpus
    if options.prompt is not None:
        explain(directory, options.prompt, exact_case=options.exact_case)
        return
    if options.exact_case:
        preserve_case(directory, options.split)
        return
    if options.controls:
        evaluate(directory, options.split, 1, shuffle=True)
    previous: list[float] = []
    for stride in (16, 4, 1) if options.controls else (1,):
        current = evaluate(directory, options.split, stride, shuffle=False)
        if previous:
            growth(previous, current)
        previous = current


if __name__ == "__main__":
    main()
