"""Use Mobility from one English half to align the origins in another half."""

from __future__ import annotations

import argparse
import itertools
import random
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from ai.training.corpus.prepare import number
from ai.training.corpus.tatoeba import DEST
from ai.training.linked.measure import (
    END,
    START,
    align,
    fraction,
    frame,
    observe,
    split,
)
from ai.training.linked.questions import OUT, read, residue, utterances
from ai.training.linked.run import needed, report

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from fractions import Fraction

    from ai.training.linked.measure import Positions
    from ai.training.linked.questions import Words
    from ai.training.linked.run import Scores

type Pairs = list[tuple[str, str]]


def subset(which: int) -> Iterator[str]:
    """Keep repeated case-folded rows on the same side of the split."""
    with (DEST / "train.txt").open(encoding="utf-8") as stream:
        for line in stream:
            if number(line.casefold()) % 2 == which:
                yield line


def suggest(source: Iterable[str]) -> tuple[Pairs, Counter[str]]:
    """Propose unambiguous mutual partners from shared narrow frames."""
    columns: dict[int, set[int]] = defaultdict(set)
    vocab: dict[str, int] = {}
    frequencies: Counter[str] = Counter()
    for line in source:
        words = line.casefold().split()
        frequencies.update(words)
        ids = [vocab.setdefault(w, len(vocab) + 3) for w in words]
        row = (START, *ids, END)
        for i, word in enumerate(ids, 1):
            columns[frame(row[i - 1], row[i + 1])].add(word)
    sizes: Counter[int] = Counter()
    pairs: Counter[tuple[int, int]] = Counter()
    for observed in columns.values():
        sizes.update(observed)
        if 2 <= len(observed) <= 8:
            pairs.update(itertools.combinations(sorted(observed), 2))
    best: dict[int, tuple[Fraction, int]] = {}
    for (a, b), shared in pairs.items():
        if shared < 2:
            continue
        score = fraction(shared, sizes[a] + sizes[b] - shared)
        for left, right in ((a, b), (b, a)):
            if left not in best or score > best[left][0]:
                best[left] = score, right
            elif score == best[left][0]:
                best[left] = score, 0
    names = {uid: w for w, uid in vocab.items()}
    kept = [
        (names[a], names[b]) for a, (_, b) in best.items() if a < b and best[b][1] == a
    ]
    return sorted(kept), frequencies


def scramble(pairs: Pairs, counts: Counter[str], seed: int) -> Pairs:
    """Permute one endpoint within frequency bands without changing participants."""
    rng = random.Random(seed)  # ruff: ignore[suspicious-non-cryptographic-random-usage]
    groups: dict[int, Pairs] = defaultdict(list)
    for x, y in pairs:
        u, v = (x, y) if rng.randrange(2) else (y, x)
        groups[counts[v].bit_length()].append((u, v))
    result: Pairs = []
    for members in groups.values():
        right = [v for _, v in members]
        rng.shuffle(right)
        result.extend((p[0], q) for p, q in zip(members, right, strict=True))
    return sorted(result)


def aliases(pairs: Pairs, vocab: dict[str, int]) -> dict[int, int]:
    """Give both members the same Mass ID when changing origins in the second half."""
    return {vocab[y]: vocab[x] for x, y in pairs if x in vocab and y in vocab}


def replace(key: int, same: dict[int, int]) -> int:
    """Reassign only the two origins, leaving the occupant unchanged."""
    left, right = split(key)
    return frame(same.get(left, left), same.get(right, right))


@dataclass
class Transfer:
    """Measure the positions acquired under an independently proposed alignment."""

    singles: dict[str, set[int]]
    paired: dict[int, int]
    permuted: dict[int, int]
    mapped: dict[str, set[int]] = field(default_factory=dict)
    control: dict[str, set[int]] = field(default_factory=dict)
    cache: dict[tuple[str, str], Scores] = field(default_factory=dict)

    @classmethod
    def from_text(
        cls,
        entries: dict[Words, Positions],
        paired: dict[int, int],
        permuted: dict[int, int],
    ) -> Transfer:
        """Store literal and transformed observations separately."""
        raw = {k[0]: e.contexts for k, e in entries.items() if len(k) == 1}
        data = cls(raw, paired, permuted)
        for word, keys in raw.items():
            data.mapped[word] = {replace(k, paired) for k in keys}
            data.control[word] = {replace(k, permuted) for k in keys}
        return data

    def comparison(self, a: str, b: str) -> Scores:
        """Count a borrowed frame only if no literal match already explains it."""
        if (a, b) in self.cache:
            return self.cache[(a, b)]
        x, y = self.singles[a], self.singles[b]
        direct = x & y
        den = len(x) + len(y) - len(direct)
        scores = {"literal": fraction(len(direct), den)}
        for label, table, same in (
            ("pair", self.mapped, self.paired),
            ("shuffled", self.control, self.permuted),
        ):
            common = table[a] & table[b]
            before = {replace(k, same) for k in direct}
            new = len(common - before)
            scores[label] = fraction(
                len(common), len(table[a]) + len(table[b]) - len(common)
            )
            scores["extra_" + label] = fraction(new, den)
            scores["plus_" + label] = fraction(new + len(direct), den)
        self.cache[(a, b)] = scores
        return scores

    def alignment(self, x: Words, y: Words, name: str) -> Fraction:
        """Compare altered words using one kind of evidence."""
        return align(x, y, lambda a, b: self.comparison(a, b)[name])

    def one(self, a: Words, b: Words) -> Scores:
        """Repeat the same order-preserving alignment for every comparison."""
        x, y = residue(a, b), residue(b, a)
        return {
            name: self.alignment(x, y, name) for name in self.comparison(x[0], y[0])
        }


def run(part: str, half: int, seed: int) -> None:
    """Apply provisional links to a second, independent set of training rows."""
    pairs, counts = suggest(subset(half))
    baseline = scramble(pairs, counts, 0)
    target = OUT / f"aliases-{half}.tsv"
    target.write_text("".join(f"{x}\t{y}\n" for x, y in pairs), encoding="utf-8")
    print(
        "Proposed",
        len(pairs),
        "in half",
        half,
        "unchanged in control",
        len({frozenset(p) for p in pairs} & {frozenset(p) for p in baseline}),
        flush=True,
    )
    rows = utterances(part)
    words: set[Words] = {w for w in needed(rows, read(part, seed)) if len(w) == 1}
    entries, vocab = observe(subset(1 - half), words)
    method = Transfer.from_text(
        entries, aliases(pairs, vocab), aliases(baseline, vocab)
    )
    report(rows, part, seed, method.one, f"transfer{half}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=["dev", "test"])
    parser.add_argument("half", type=int, choices=[0, 1])
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()
    run(args.part, args.half, args.seed)
