"""Test what a recurring change in Mass says about signed Mobility."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterator

type Pair = tuple[str, str]
type Row = set[tuple[int, str]]
type Matrix = dict[str, Row]
type Slots = dict[str, tuple[int, Row]]
type Changes = dict[Pair, list[Pair]]
type Votes = Counter[tuple[int, int]]

MIN_PAIRS = 10


def occurrences(path: Path, mode: str) -> Iterator[tuple[str, int, Row]]:
    """Return a Mass, sentence index and signed positions relative to both neighbors."""
    with path.open(encoding="utf-8") as source:
        for index, line in enumerate(source):
            words = line.split()
            anchors = words if mode == "case" else line.casefold().split()
            padded = ["<start>", *anchors, "<end>"]
            first = True
            for i, word in enumerate(words):
                if not word.isalpha():
                    continue
                if mode != "endings" and (
                    first or not (word.islower() or word.istitle())
                ):
                    first = False
                    continue
                mass = word.casefold() if mode == "endings" else word
                yield mass, index, {(1, padded[i]), (-1, padded[i + 2])}


def first_slots(path: Path, mode: str) -> Slots:
    """Use just one held-out slot per spelling."""
    slots: Slots = {}
    for word, index, row in occurrences(path, mode):
        slots.setdefault(word, (index, row))
    return slots


def spellings(vocab: set[str], mode: str) -> Iterator[tuple[Pair, Pair]]:
    """Pair forms by initial case or by the tails after their longest shared prefix."""
    if mode != "endings":
        for word in sorted(vocab):
            if word.islower() and word.capitalize() in vocab:
                yield ("lower", "title"), (word, word.capitalize())
        return
    tails: dict[str, list[str]] = defaultdict(list)
    for word in sorted(vocab):
        for cut in range(max(3, len(word) - 3), len(word) + 1):
            tails[word[:cut]].append(word[cut:])
    for prefix, ends in tails.items():
        for a, b in combinations(ends, 2):
            if not a or not b or a[0] != b[0]:
                yield (a, b), (prefix + a, prefix + b)


def separate(slots: Slots, words: Pair, sources: Pair) -> bool:
    """Avoid neighboring answers and require two different sentences."""
    i, left = slots[words[0]]
    j, right = slots[words[1]]
    hidden = {word.casefold() for word in words + sources}
    return i != j and all(w.casefold() not in hidden for _, w in left | right)


def forms(slots: Slots, changes: Changes, mode: str) -> Iterator[tuple[Pair, Pair]]:
    """Select disjoint test words, preferring changes with more training examples."""
    choices = [
        (-len(changes[rule]), pair, rule)
        for rule, pair in spellings(set(slots), mode)
        if rule in changes
    ]
    used: set[str] = set()
    for _, words, rule in sorted(choices):
        if used.isdisjoint(words) and separate(slots, words, words):
            used.update(words)
            yield words, rule


def unseen(
    slots: Slots, counts: Counter[str], changes: Changes
) -> Iterator[tuple[Pair, Pair, Pair]]:
    """Match two unseen words whose known alternatives undergo the same change."""
    choices: dict[str, list[tuple[int, str, Pair]]] = defaultdict(list)
    for rule, (a, b) in spellings(set(counts) | set(slots), "endings"):
        if rule not in changes or (a in counts) == (b in counts):
            continue
        if a in counts:
            choices[b].append((len(changes[rule]), a, rule))
        else:
            choices[a].append((len(changes[rule]), b, rule[::-1]))
    groups: dict[Pair, list[Pair]] = defaultdict(list)
    for word, alternatives in choices.items():
        _, source, rule = max(alternatives)
        groups[rule].append((word, source))
    for rule, pairs in groups.items():
        pairs.sort(key=lambda pair: (counts[pair[1]], pair[0]))
        for (a, x), (b, y) in zip(pairs[::2], pairs[1::2], strict=False):
            if separate(slots, (a, b), (x, y)):
                yield (a, b), (x, y), rule


def difference(row: Row, left: Row, right: Row) -> int:
    """Count signed positions shared with the left side minus the right side."""
    return len(row & left) - len(row & right)


def decide(delta: int) -> int:
    """Express a preference, preserving ties."""
    return (delta > 0) - (delta < 0)


def align(votes: Votes, *, across: bool) -> tuple[int, int]:
    """Compare the observed pairs with every possible cross-pair of their columns."""
    paired = 0
    left: Counter[int] = Counter()
    right: Counter[int] = Counter()
    for (a, b), count in votes.items():
        left[a] += count
        right[b] += count
        if across:
            # Which known word and which slot does this pair favor?
            paired += a * b * count
        elif a == -b:
            # Do the two forms favor opposite slots?
            paired += a * count
    if across:
        return paired, (left[1] - left[-1]) * (right[1] - right[-1])
    return paired, left[1] * right[-1] - left[-1] * right[1]


def compare(
    matrix: Matrix,
    examples: list[Pair],
    sources: Pair,
    slots: tuple[Row, Row],
    *,
    across: bool,
) -> tuple[dict[str, int], Votes]:
    """Score both assignments. A positive margin favors the supplied order."""
    x = matrix.get(sources[0], set())
    y = matrix.get(sources[1], set())
    direct = difference(x, *slots) - difference(y, *slots)
    first = (x, y) if across else slots
    votes: Votes = Counter()
    scrambled: Votes = Counter()
    for i, (u, v) in enumerate(examples):
        a = decide(difference(matrix[u], *first))
        b = decide(difference(matrix[v], *slots))
        votes[(a, b)] += 1
        if not across:
            scrambled[(a, b) if i % 2 else (b, a)] += 1
    paired, columns = align(votes, across=across)
    result = {
        "direct": direct,
        "paired": paired,
        "columns": columns,
        "direct/paired": direct or paired,
        "direct/columns": direct or columns,
    }
    if across:
        reverse = [{(-d, w) for d, w in slot} for slot in slots]
        result["reversed"] = difference(x, *reverse) - difference(y, *reverse)
    else:
        result["scrambled"] = align(scrambled, across=False)[1]
    return result, votes


def train(path: Path, mode: str) -> tuple[Matrix, Counter[str], Changes]:
    """Collect Mobility rows and spelling changes from training Masses."""
    matrix: Matrix = defaultdict(set)
    counts: Counter[str] = Counter()
    for word, _, row in occurrences(path / "train.txt", mode):
        matrix[word].update(row)
        counts[word] += 1
    changes: Changes = defaultdict(list)
    for rule, pair in spellings(set(matrix), mode):
        changes[rule].append(pair)
    changes = {k: sorted(v) for k, v in changes.items() if len(v) >= MIN_PAIRS}
    if mode == "endings":
        for rule, pairs in list(changes.items()):
            changes[rule[::-1]] = [(b, a) for a, b in pairs]
    return matrix, counts, changes


def report(totals: dict[Pair, Counter[int]]) -> None:
    """Give half credit for ties and also show their count."""
    for (group, method), tally in totals.items():
        n = tally.total()
        rate = (tally[1] + tally[0] / 2) / n
        print(group, method, n, tally[1], tally[0], tally[-1], f"{rate:.1%}")


def probes(
    slots: Slots, counts: Counter[str], changes: Changes, mode: str
) -> Iterator[tuple[Pair, Pair, Pair, list[Pair]]]:
    """Require enough training examples after removing the queried words."""
    tests = [(words, words, rule) for words, rule in forms(slots, changes, mode)]
    if mode == "endings":
        tests.extend(unseen(slots, counts, changes))
    for words, sources, rule in tests:
        excluded = set(words + sources)
        examples = [pair for pair in changes[rule] if excluded.isdisjoint(pair)]
        if len(examples) >= MIN_PAIRS:
            yield words, sources, rule, examples


def experiment(path: Path, split: str, mode: str, *, details: bool) -> None:
    """Train only on train.txt. Test one first occurrence per selected Mass."""
    matrix, counts, changes = train(path, mode)
    slots = first_slots(path / f"{split}.txt", mode)
    print(
        path.name,
        split,
        mode,
        "held-out types",
        len(slots),
        "unseen",
        len(slots.keys() - counts.keys()),
    )
    totals: dict[Pair, Counter[int]] = defaultdict(Counter)
    for words, sources, rule, examples in probes(slots, counts, changes, mode):
        across = words != sources
        (i, left), (j, right) = (slots[w] for w in words)
        results, votes = compare(
            matrix, examples, sources, (left, right), across=across
        )
        groups = (
            ["unseen"]
            if across
            else ["forms", f"known={sum(w in counts for w in words)}"]
        )
        if details:
            print(
                groups[0],
                words,
                sources,
                rule,
                (i, j),
                len(examples),
                results,
                dict(votes),
            )
        for group in groups:
            for method, score in results.items():
                totals[(group, method)][decide(score)] += 1
    report(totals)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", choices=("dev", "test"), default="test")
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    print("group method pairs correct tied wrong accuracy")
    for corpus in ("brown", "books"):
        for study in ("endings", "case", "folded"):
            experiment(
                Path("tmp/symbols") / corpus, args.split, study, details=args.details
            )
