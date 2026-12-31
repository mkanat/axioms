"""Join letter Collections exactly, without enumerating all letter orders."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from itertools import takewhile
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.letters.run import (
    END,
    MAX_SIZE,
    START,
    Evidence,
    bag,
    fragments,
    orders,
    rows,
)

if TYPE_CHECKING:
    from collections.abc import Iterable

type Pattern = tuple[str, str, str]


def aligned(evidence: Evidence, letters: str, side: str) -> list[tuple[str, str]]:
    """Extend one end while each complete fragment has a training witness."""
    pending = [(side, letters)]
    cursor = 0
    while cursor < len(pending):
        fragment, rest = pending[cursor]
        cursor += 1
        for letter in sorted(set(rest)):
            longer = fragment + letter if side == START else letter + fragment
            if longer in evidence.chunks:
                pending.append((longer, rest.replace(letter, "", 1)))
    # Breadth-first extension guarantees decreasing length after reversal.
    pending.reverse()
    return pending


def join(evidence: Evidence, letters: str) -> list[Pattern]:
    """Find all best pairs as prefix, unordered middle and nonoverlapping suffix."""
    ends = aligned(evidence, letters, END)
    best = (-1, 0, 0)
    patterns: list[Pattern] = []
    for first, remaining in aligned(evidence, letters, START):
        left = first[1:]
        for last, _ in ends:
            extent = len(first) + len(last) - 2
            if extent < best[0]:
                break
            overlap = max(extent - len(letters), 0)
            if not left.endswith(last[:overlap]):
                continue
            right = last[overlap:-1]
            if not Counter(right) <= Counter(remaining):
                continue
            a, b = evidence.chunks[first], evidence.chunks[last]
            score = (extent, min(a, b), max(a, b))
            if score > best:
                best = score
                patterns = []
            if score == best:
                middle = remaining
                for letter in right:
                    middle = middle.replace(letter, "", 1)
                patterns.append((left, middle, right))
    return patterns


def credit(word: str, patterns: list[Pattern]) -> float:
    """Score one ordering of the input bag across disjoint optimal patterns."""
    if not any(word.startswith(a) and word.endswith(b) for a, _, b in patterns):
        return 0.0
    return 1 / sum(orders(m) for _, m, _ in patterns)


def verify(evidence: Evidence, bags: Iterable[str]) -> None:
    """Compare exact sets by containment and cardinality for small bags."""
    checked = 0
    for letters in bags:
        if len(letters) <= MAX_SIZE:
            patterns = join(evidence, letters)
            exhaustive = evidence.spell(letters)["collections"]
            if len(exhaustive) != sum(orders(m) for _, m, _ in patterns) or any(
                not credit(word, patterns) for (word,) in exhaustive
            ):
                raise ValueError(f"Winners differ for {letters}")
            checked += 1
    print(f"Verified {checked} bags against exhaustive search")


def one_side(evidence: Evidence, letters: str, side: str) -> list[Pattern]:
    """Keep all orders attaining the longest match at just one boundary."""
    options = aligned(evidence, letters, side)
    width = len(options[0][0])
    return [
        (frag[1:], rest, "") if side == START else ("", rest, frag[:-1])
        for frag, rest in takewhile(lambda pair: len(pair[0]) == width, options)
    ]


def evaluate(evidence: Evidence, forms: set[str]) -> None:
    """Measure extension to longer words with previously unobserved letter bags."""
    embedded = fragments(evidence.counts)
    totals: dict[str, dict[str, float]] = defaultdict(lambda: defaultdict(float))
    for word in sorted(forms):
        if len(word) <= MAX_SIZE:
            continue
        letters = bag(word)
        patterns = join(evidence, letters)
        left = one_side(evidence, letters, START)
        right = one_side(evidence, letters, END)
        groups = ["all", str(len(word)), "embedded" if word in embedded else "new"]
        if word not in embedded and min(len(left[0][1]), len(right[0][1])) >= 2:
            groups.append("two_free")
        for group in groups:
            bucket = totals[group]
            bucket["N"] += 1
            bucket["chance"] += 1 / orders(word)
            bucket["start"] += credit(word, left)
            bucket["end"] += credit(word, right)
            bucket["joint"] += credit(word, patterns)
            bucket["reversed"] += credit(word[::-1], patterns)
    for group, values in totals.items():
        print(group, *(f"{k}={v:.6f}" for k, v in values.items()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test", "show"))
    parser.add_argument("letters", nargs="*")
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    for corpus in ("brown", "books"):
        root = Path("tmp/symbols") / corpus
        print(corpus, args.split)
        data = Evidence(rows(root / "train.txt"))
        if args.split == "show":
            for token in args.letters:
                ordered = bag(token.casefold())
                print(ordered, orders(ordered), "possible orders")
                for prefix, middle, suffix in join(data, ordered):
                    print(prefix + ("[" + middle + "]" if middle else "") + suffix)
            continue
        unknown = {
            word
            for line in rows(root / f"{args.split}.txt")
            for word in line
            if word.isalpha() and bag(word) not in data.words
        }
        if args.verify:
            verify(data, sorted({bag(w) for w in unknown}))
        evaluate(data, unknown)
