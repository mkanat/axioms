"""Find a movable Mass by holding the other Masses stationary in three rows."""

from __future__ import annotations

import hashlib
import itertools
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import cache
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterator

ROOT = Path("tmp/symbols")
SMALL = ("brown", "books")
type Pair = tuple[str, str]
type Witnesses = dict[Pair, set[Pair]]


def small_rows() -> Iterator[str]:
    """Read the small discovery corpora."""
    for name in SMALL:
        with (ROOT / name / "train.txt").open(encoding="utf-8") as body:
            yield from body


@cache
def assignments() -> bytes:
    """Keep repeated paragraphs only in the earliest fold that contains them."""
    first = {
        hashlib.sha256(line.casefold().encode()).digest(): 0 for line in small_rows()
    }
    digests: list[bytes] = []
    folds = bytearray()
    with (
        (ROOT / "wiki/train.txt").open(encoding="utf-8") as wiki,
        (ROOT / "wiki/train.ids").open(encoding="utf-8") as ids,
    ):
        for line, article in zip(wiki, ids, strict=True):
            fold = int(article.removeprefix("train")) % 5
            key = hashlib.sha256(line.casefold().encode()).digest()
            first[key] = min(fold, first.get(key, fold))
            folds.append(fold)
            digests.append(key)
    for i, key in enumerate(digests):
        if folds[i] != first[key]:
            folds[i] = 255
    print("Paragraphs excluded from later folds", folds.count(255))
    return bytes(folds)


def rows(fold: int) -> Iterator[list[str]]:
    """Keep whole Wiki articles together. Add the small training corpora to fold 0."""
    if not fold:
        for line in small_rows():
            yield line.casefold().split()
    with (ROOT / "wiki/train.txt").open(encoding="utf-8") as wiki:
        for line, group in zip(wiki, assignments(), strict=True):
            if group == fold:
                yield line.casefold().split()


def windows(fold: int, width: int) -> Iterator[str]:
    """Do not close up positions across punctuation or row boundaries."""
    for row in rows(fold):
        run = 0
        for i, word in enumerate(row):
            run = run + 1 if word.isalpha() else 0
            if run >= width:
                yield " ".join(row[i + 1 - width : i + 1])


def reversed_orders(observed: set[str], frames: Witnesses) -> None:
    """Find X A B Y and X B A Y. Each block can be the moving one."""
    for line in observed:
        terms = line.split()
        x, y = terms[0], terms[-1]
        a = " ".join(terms[1:-2])
        b = terms[-2]
        if len(set(terms[1:-1])) != len(terms) - 2:
            continue
        if f"{x} {b} {a} {y}" in observed:
            frames.setdefault((a, b), set()).add((x, y))
            frames.setdefault((b, a), set()).add((x, y))


def stationary(frames: Witnesses, shorter: set[str]) -> Witnesses:
    """Require X B Y to count A as moving around B, independently of the reverse."""
    result: Witnesses = {}
    for (a, b), pairs in frames.items():
        keep = {(x, y) for x, y in pairs if f"{x} {b} {y}" in shorter}
        if keep:
            result[(a, b)] = keep
    return result


def support(frames: Witnesses) -> Counter[str]:
    """Count distinct (X, B, Y) for each A across the allowed block sizes."""
    result = Counter[str]()
    for (a, _), pairs in frames.items():
        result[a] += len(pairs)
    return result


@dataclass
class Movement:
    """A record of witnessed displacements and their denominators."""

    frames: Witnesses
    shifts: Counter[str]
    counts: Counter[str]

    def rate(self, word: str) -> float:
        """Count frames per occurrence for words with at least three witnesses."""
        return self.shifts[word] / self.counts[word] if self.shifts[word] >= 3 else 0

    def leading(self, *, phrases: bool = False) -> list[str]:
        """Rank symbols, distinguishing single words from longer Collections."""
        words = [w for w in self.shifts if (" " in w) == phrases and self.rate(w)]
        return sorted(words, key=lambda w: (-self.rate(w), w))[:20]


def common_ending(words: list[str]) -> str:
    """Align written Masses at End and find their most frequent final letter pair."""
    return Counter(w[-2:] for w in words).most_common(1)[0][0]


def compare_origins(training: Movement) -> None:
    """Compare simple signed adjacency with holding X and Y fixed for words."""
    pairs = set(windows(0, 2))
    score = Counter[str]()
    for pair in pairs:
        a, b = pair.split()
        if a != b and f"{b} {a}" in pairs:
            score[a] += 1
    one = {k: v for k, v in training.frames.items() if k[1].isalpha()}
    print("Both signs alone", ", ".join(Movement({}, score, training.counts).leading()))
    print(
        "Three rows with a one-word pivot",
        ", ".join(Movement(one, support(one), training.counts).leading()),
    )


def discover(fold: int) -> Movement:
    """Gather new witnesses from scratch, holding one window width at a time."""
    mirrored: Witnesses = {}
    for width in (4, 5):
        reversed_orders(set(windows(fold, width)), mirrored)
    needed = {f"{x} {b} {y}" for (_, b), pairs in mirrored.items() for x, y in pairs}
    found = set[str]()
    for width in (3, 4):
        found.update(needed.intersection(windows(fold, width)))
    frames = stationary(mirrored, found)
    shifts = support(frames)
    counts = Counter[str]()
    for row in rows(fold):
        counts.update(row)
        for a, b in itertools.pairwise(row):
            if (block := f"{a} {b}") in shifts:
                counts[block] += 1
    print(f"Fold {fold}: {sum(n for w, n in counts.items() if ' ' not in w):,} tokens")
    pairs_only = Movement(mirrored, support(mirrored), counts)
    print("Before omission check", len(mirrored), sum(map(len, mirrored.values())))
    print("Before top 20", ", ".join(pairs_only.leading()))
    print("After omission check", len(frames), sum(shifts.values()), len(shifts))
    result = Movement(frames, shifts, counts)
    if not fold:
        compare_origins(result)
        ending = common_ending(result.leading())
        for group in (counts, shifts, {w: n for w, n in shifts.items() if n >= 3}):
            words = [w for w in group if w.isalpha()]
            print(
                "Ending",
                ending,
                sum(w.endswith(ending) for w in words),
                "of",
                len(words),
            )
    return result


def matched(
    training: Movement, audit: Movement, ending: str, *, exposed: bool
) -> tuple[int, int, float, int]:
    """Compare previously unmoved words at equal training frequency."""
    suffix: dict[tuple[int, int], list[bool]] = defaultdict(list)
    controls: dict[tuple[int, int], list[bool]] = defaultdict(list)
    for word, n in training.counts.items():
        if not word.isalpha() or training.shifts[word]:
            continue
        # The stricter control also needs enough exposure for both orders to
        # appear. Audit counts are used only in this retrospective comparison.
        if exposed and audit.counts[word] < 2:
            continue
        band = audit.counts[word].bit_length() if exposed else 0
        group = suffix if word.endswith(ending) else controls
        group[(n, band)].append(bool(audit.shifts[word]))
    keys = suffix.keys() & controls.keys()
    total = sum(len(suffix[k]) for k in keys)
    hits = sum(sum(suffix[k]) for k in keys)
    expected = sum(len(suffix[k]) * sum(controls[k]) / len(controls[k]) for k in keys)
    return hits, total, round(expected, 2), sum(map(len, suffix.values())) - total


def replication(training: Movement, ending: str, fold: int) -> None:
    """Repeat the ranking from scratch and test for new shifts."""
    audit = discover(fold)
    fresh = [w for w in audit.leading() if w not in training.leading()]
    print("Top words", ", ".join(audit.leading()))
    print("Ending in top 20", sum(w.endswith(ending) for w in audit.leading()))
    print(
        "Outside training top 20",
        sum(w.endswith(ending) for w in fresh),
        "of",
        len(fresh),
    )
    print("New shifts, eligible words, matched expectation, unmatched")
    print("Training count", *matched(training, audit, ending, exposed=False))
    print(
        "Training count and audit band", *matched(training, audit, ending, exposed=True)
    )
