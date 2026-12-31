"""Recover a missing end of a word, allowing previously unseen spellings."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.mass.run import first_slots, train

if TYPE_CHECKING:
    from ai.training.mass.run import Changes, Matrix, Pair, Row


def prefix(word: str, matrix: Matrix) -> str:
    """Reveal the shortest training word of four or more letters before the cut."""
    return next((word[:i] for i in range(4, len(word)) if word[:i] in matrix), "")


def unique(scores: dict[str, tuple[int, int]]) -> str:
    """Abstain on no evidence or an unresolved tie."""
    if not scores:
        return ""
    best = max(scores.values())
    winners = [w for w, score in scores.items() if score == best]
    return winners[0] if len(winners) == 1 else ""


class Endings:
    """Align the last visible letter, then the two neighboring words."""

    def __init__(self, matrix: Matrix, counts: Counter[str], changes: Changes) -> None:
        """Index recurring additions by last letter and signed word position."""
        self.matrix = matrix
        self.counts = counts
        self.known: dict[str, list[str]] = defaultdict(list)
        self.by_letter: dict[str, list[Pair]] = defaultdict(list)
        self.by_cell: dict[tuple[str, int, str], set[Pair]] = defaultdict(set)
        sizes: dict[str, tuple[int, int]] = {}
        for word in matrix:
            if start := prefix(word, matrix):
                self.known[start].append(word)
        for (before, tail), pairs in changes.items():
            if before:
                continue
            sizes[tail] = (len(pairs), 0)
            for base, word in pairs:
                self.by_letter[base[-1]].append((base, tail))
                for d, anchor in matrix[word]:
                    self.by_cell[(base[-1], d, anchor)].add((base, tail))
        self.common = unique(sizes)

    def predict(self, start: str, slot: Row) -> dict[str, str]:
        """Use the visible letters and signed slot alone, with no candidate hints."""
        letter = start[-1]
        mass = Counter(t for w, t in self.by_letter[letter] if w != start)
        result = {
            "common": start + self.common if self.common else "",
            "letter": unique({start + t: (n, 0) for t, n in mass.items()}),
        }
        for name, sign in (("signed", 1), ("reversed", -1)):
            examples: set[Pair] = set()
            for d, anchor in slot:
                examples.update(self.by_cell.get((letter, sign * d, anchor), ()))
            matches = Counter(t for w, t in examples if w != start)
            result[name] = unique({start + t: (matches[t], n) for t, n in mass.items()})
        observed = {
            w: (len(slot & self.matrix[w]), self.counts[w]) for w in self.known[start]
        }
        result["known"] = unique(observed)
        hit = any(overlap for overlap, _ in observed.values())
        result["combined"] = result["known"] if hit else result["signed"]
        result["fallback-letter"] = result["known"] or result["letter"]
        result["fallback"] = result["known"] or result["signed"]
        return result


def evaluate(source: str, target: str, split: str, *, details: bool) -> None:
    """Score first occurrences, counting abstentions as misses."""
    root = Path("tmp/symbols")
    endings = Endings(*train(root / source, "endings"))
    slots = first_slots(root / target / f"{split}.txt", "endings")
    totals: dict[str, Counter[str]] = defaultdict(Counter)
    eligible = unseen = possible = 0
    for word, (i, slot) in slots.items():
        start = prefix(word, endings.matrix)
        if not start or any(w == word for _, w in slot):
            continue
        eligible += 1
        predictions = endings.predict(start, slot)
        novel = word not in endings.matrix
        unseen += novel
        if novel:
            possible += any(
                t == word[len(start) :] for _, t in endings.by_letter[start[-1]]
            )
        for method, guess in predictions.items():
            tally = totals[method]
            tally["abstain"] += not guess
            tally["correct"] += guess == word
            tally["generated"] += bool(guess) and guess not in endings.matrix
            tally["unseen"] += novel and guess == word
        if details:
            print(i, start, word, novel, predictions)
    print(
        source,
        target,
        split,
        "types",
        len(slots),
        "eligible",
        eligible,
        "unseen",
        unseen,
        "reachable unseen",
        possible,
    )
    print(
        "method abstentions correct accuracy novel_guesses correct_novel novel_accuracy"
    )
    for name, tally in totals.items():
        print(
            name,
            tally["abstain"],
            tally["correct"],
            f"{tally['correct'] / eligible:.1%}",
            tally["generated"],
            tally["unseen"],
            f"{tally['unseen'] / unseen:.1%}",
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", choices=("dev", "test"), default="test")
    parser.add_argument("--details", action="store_true")
    parser.add_argument(
        "--wiki", action="store_true", help="Also apply Brown training to WikiText."
    )
    args = parser.parse_args()
    for corpus in ("brown", "books"):
        evaluate(corpus, corpus, args.split, details=args.details)
    if args.wiki:
        evaluate("brown", "wiki", args.split, details=args.details)
