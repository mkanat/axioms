"""Construct spellings and whole lines from unordered letters at every word.

Two shorter parts, aligned on Start and End, can specify an unseen word.

>>> Evidence([("real", "lead")]).spell("ader")["collections"]
[('read',)]
>>> Evidence([]).spell("aab")["collections"]
[('aab',), ('aba',), ('baa',)]

The internal contact can overturn two stronger separate observations.

>>> data = Evidence([("i", "saw", "no", "one")]
...                 + [("i", "was", "blue"), ("left", "on", "one")] * 2)
>>> scrambled = scramble(("i", "was", "on", "one"))
>>> scrambled == scramble(("i", "saw", "no", "one"))
True
>>> _, (_, _, selected), _ = data.construct(scrambled)
>>> selected["separate"], selected["joint"]
([('was', 'on')], [('saw', 'no')])
"""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from itertools import pairwise, permutations, product
from math import factorial, prod
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

type Row = tuple[str, ...]
type Scores = dict[str, tuple[int, ...]]
type Winners = dict[str, list[Row]]
type Totals = dict[str, dict[str, float]]
START = "\x01"
END = "\x02"
MAX_SIZE = 7
WORD_RULES = ("mass", "separate", "joint", "reversed")


def bag(word: str) -> str:
    """Preserve letter identities and multiplicities, discarding every position."""
    return "".join(sorted(word))


def orders(letters: str) -> int:
    """Count distinct arrangements given letter multiplicities."""
    return factorial(len(letters)) // prod(
        factorial(n) for n in Counter(letters).values()
    )


def rows(path: Path) -> Iterator[Row]:
    """Fold case before constructing either kind of alignment."""
    with path.open(encoding="utf-8") as source:
        for line in source:
            yield tuple(line.casefold().split())


def winners(choices: Iterable[tuple[Row, Scores]]) -> Winners:
    """Keep every highest-scoring construction for each rule."""
    best: Scores = {}
    tied: Winners = {}
    for option, scores in choices:
        for rule, score in scores.items():
            if rule not in best or score > best[rule]:
                best[rule] = score
                tied[rule] = [option]
            elif score == best[rule]:
                tied[rule].append(option)
    return tied


class Evidence:
    """Record aligned letter Collections and signed word contacts."""

    def __init__(self, training: Iterable[Row]) -> None:
        """Count each training spelling once for letters. Keep word repetitions."""
        self.counts: Counter[str] = Counter()
        self.contacts: Counter[tuple[str, str]] = Counter()
        for line in training:
            self.counts.update(line)
            self.contacts.update(pairwise((START, *line, END)))
        self.words: dict[str, list[str]] = defaultdict(list)
        self.chunks: Counter[str] = Counter()
        self.novel: dict[str, Winners] = {}
        self.edges: Counter[tuple[str, str]] = Counter()
        for word in self.counts:
            if word.isalpha():
                self.words[bag(word)].append(word)
                self.edges.update(pairwise(START + word + END))
                for width in range(1, len(word) + 1):
                    self.chunks[START + word[:width]] += 1
                    self.chunks[word[-width:] + END] += 1

    def letter_scores(self, word: str) -> Scores:
        """Prefer positions supported by two independently movable boundaries."""
        left = right = 0
        while left < len(word) and START + word[: left + 1] in self.chunks:
            left += 1
        while right < len(word) and word[-right - 1 :] + END in self.chunks:
            right += 1
        first = self.chunks[START + word[:left]]
        last = self.chunks[word[len(word) - right :] + END]
        edges = sorted(self.edges[p] for p in pairwise(START + word + END))
        return {
            "positions": (sum(n > 0 for n in edges),),
            "counts": tuple(edges),
            "start": (left,),
            "end": (right,),
            "both": (left + right,),
            "collections": (left + right, min(first, last), max(first, last)),
        }

    def spell(self, letters: str) -> Winners:
        """Try every distinct ordering for short bags absent from training."""
        if len(letters) > MAX_SIZE:
            return {"collections": [("",)]}
        if letters not in self.novel:
            options = sorted({"".join(p) for p in permutations(letters)})
            self.novel[letters] = winners(
                ((word,), self.letter_scores(word)) for word in options
            )
        return self.novel[letters]

    def word_scores(self, left: str, run: Row, right: str) -> Scores:
        """Order equal-sized sets of contacts by their weakest witnesses first."""
        edges = [self.contacts[p] for p in pairwise((left, *run, right))]
        # Reverse where the training words occur, keeping the boundaries fixed.
        reverse = [
            self.contacts[(START if b == END else b, END if a == START else a)]
            for a, b in pairwise((left, *run, right))
        ]
        counts = tuple(sorted(self.counts[word] for word in run))
        return {
            "mass": counts,
            "separate": tuple(sorted((edges[0], edges[-1]))) + counts,
            "joint": tuple(sorted(edges)) + counts,
            "reversed": tuple(sorted(reverse)) + counts,
        }

    def construct(self, scrambled: Row) -> Iterator[tuple[int, list[Row], Winners]]:
        """Solve each run between fixed anchors. Empty anchors have no contacts."""
        inventory = [
            tuple(self.words.get(w, ("",))) if w.isalpha() else (w,) for w in scrambled
        ]
        first = 0
        while first < len(inventory):
            options = inventory[first]
            if len(options) == 1:
                answers: list[Row] = (
                    [options]
                    if options[0]
                    else self.spell(scrambled[first])["collections"]
                )
                yield first, [options], dict.fromkeys(WORD_RULES, answers)
                first += 1
                continue
            stop = first + 1
            while stop < len(inventory) and len(inventory[stop]) > 1:
                stop += 1
            left = inventory[first - 1][0] if first else START
            right = inventory[stop][0] if stop < len(inventory) else END
            choices = inventory[first:stop]
            fills = winners(
                (run, self.word_scores(left, run, right)) for run in product(*choices)
            )
            yield first, choices, fills
            first = stop


def report_words(
    totals: Totals,
    counts: Counter[str],
    choices: list[Row],
    fills: Winners,
    target: Row,
) -> None:
    """Credit a position in proportion to its share of tied winning assignments."""
    for j, word in enumerate(target):
        groups = ["ambiguous"]
        if len(choices) > 1:
            groups.append("consecutive")
        if word not in choices[j]:
            groups.append("absent")
        elif counts[word] < max(counts[w] for w in choices[j]):
            groups.append("minority")
        for group in groups:
            bucket = totals[group]
            bucket["N"] += 1
            for name, ties in fills.items():
                bucket[name] += sum(t[j] == word for t in ties) / len(ties)


def fragments(words: Iterable[str]) -> set[str]:
    """Collect the possible four-letter and longer substrings for evaluation."""
    return {
        word[i:j]
        for word in words
        if word.isalpha()
        for i in range(len(word) - 3)
        for j in range(i + 4, len(word) + 1)
    }


def report_letters(totals: Totals, evidence: Evidence, novel_forms: set[str]) -> None:
    """Count distinct unseen forms, including a strict no-substring subset."""
    embedded = fragments(evidence.counts)
    for word in sorted(novel_forms):
        choices = evidence.novel[bag(word)]
        groups = ("all", str(len(word)), "embedded" if word in embedded else "new")
        for group in groups:
            bucket = totals[group]
            bucket["N"] += 1
            bucket["chance"] += 1 / orders(word)
            for name, ties in choices.items():
                bucket[name] += ((word,) in ties) / len(ties)
            top = choices["collections"]
            bucket["reversed"] += ((word[::-1],) in top) / len(top)


def scramble(line: Row) -> Row:
    """Replace all purely alphabetic tokens with letter bags at once."""
    return tuple(bag(w) if w.isalpha() else w for w in line)


def evaluate(evidence: Evidence, sample: Iterable[Row]) -> None:
    """Score complete lines independently of the individual word tallies."""
    totals: Totals = defaultdict(lambda: defaultdict(float))
    novel_forms: set[str] = set()
    unseen: set[str] = set()
    for line in sample:
        complete = dict.fromkeys(WORD_RULES, 1.0)
        ambiguous = False
        includes_unseen = False
        for word in line:
            if word.isalpha() and word not in evidence.counts:
                includes_unseen = True
                if 4 <= len(word) <= MAX_SIZE:
                    unseen.add(word)
        for offset, choices, fills in evidence.construct(scramble(line)):
            target = line[offset : offset + len(choices)]
            if len(choices[0]) > 1:
                ambiguous = True
                report_words(totals, evidence.counts, choices, fills, target)
            elif not choices[0][0] and 4 <= len(target[0]) <= MAX_SIZE:
                novel_forms.add(target[0])
            for name, ties in fills.items():
                complete[name] *= (target in ties) / len(ties)
        if ambiguous:
            bucket = totals["lines"]
            if not includes_unseen:
                bucket["known_joint"] += complete["joint"]
            bucket["N"] += 1
            for name, credit in complete.items():
                bucket[name] += credit
    print(
        f"Unseen 4-7 letter types {len(unseen)}, with no known anagram {len(novel_forms)}"
    )
    report_letters(totals, evidence, novel_forms)
    for group, values in sorted(totals.items()):
        print(
            f"{group} n={values['N']:.0f}",
            *(f"{k}={v:.3f}" for k, v in values.items() if k != "N"),
        )


def show(evidence: Evidence, text: str) -> None:
    """Show exact choices by position for a space-separated input."""
    scrambled = scramble(tuple(text.casefold().split()))
    for i, options, fills in evidence.construct(scrambled):
        print(
            " ".join(scrambled[i : i + len(options)]),
            "=>",
            " | ".join(" ".join(words) or "?" for words in fills["joint"]),
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test", "show"))
    parser.add_argument("text", nargs="?", default="")
    args = parser.parse_args()
    for corpus in ("brown", "books"):
        root = Path("tmp/symbols") / corpus
        print(corpus, args.split)
        model = Evidence(rows(root / "train.txt"))
        if args.split == "show":
            show(model, args.text)
        else:
            evaluate(model, rows(root / f"{args.split}.txt"))
