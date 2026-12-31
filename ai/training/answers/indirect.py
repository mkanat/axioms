"""Find an intermediate origin, screening the two sides for direct evidence."""

from __future__ import annotations

from collections import Counter, defaultdict
from itertools import groupby
from math import sqrt
from typing import TYPE_CHECKING, NamedTuple

from ai.training.answers.roles import occurrences

if TYPE_CHECKING:
    from ai.training.answers.discover import Words
    from ai.training.answers.run import Choice, Writer

LIMIT = 8


def triples(mass: str) -> set[str]:
    """All consecutive triples of letters in a folded word."""
    return {mass[i : i + 3] for i in range(len(mass) - 2) if mass[i : i + 3].isalpha()}


class First(NamedTuple):
    """Original evidence available after suppressing rows with any possible Y."""

    rows: set[int]
    left: int
    links: dict[int, int]


class Path(NamedTuple):
    """Source row counts and all routes supporting the selected Y."""

    rows: int
    retained: int
    origins: dict[str, int]
    routes: dict[str, dict[str, int]]
    chosen: dict[str, Choice]


class Indirect:
    """Restrict the possible Y to the form of the two original observations."""

    def __init__(self, writer: Writer) -> None:
        """Use only single words observed with a capital initial."""
        self.writer = writer
        self.index = writer.links.index
        self.targets = {
            codes[0]: key
            for codes, key in writer.links.options.items()
            if len(key) == 1 and writer.options.options[key].words[0][0].isupper()
        }
        self.blocked = set(self.targets)

    def first(self, echo: Words) -> First:
        """Pick intermediaries using no X row that also supplies a possible Y."""
        idx = self.index
        phrase = tuple(idx.encode(echo))
        left = 0
        all_rows = {idx.row(p) for p in occurrences(idx, phrase)}
        counts: Counter[int] = Counter()
        for r in all_rows:
            start, end = idx.starts[r : r + 2]
            words = set(idx.text[start : end - 1]).difference(phrase)
            if not self.blocked.isdisjoint(words):
                continue
            left += 1
            counts.update(
                w
                for w in words
                if idx.words[w][0].isalpha() and 100 <= idx.frequency(w) <= 15_000
            )
        best = sorted(
            counts, key=lambda w: (-(counts[w] ** 2) / idx.frequency(w), -counts[w], w)
        )
        return First(all_rows, left, {w: counts[w] for w in best[:LIMIT]})

    def second(self, word: int, blocked: set[int]) -> Counter[int]:
        """Allow Y only in a different article that has no occurrence of X."""
        idx = self.index
        votes: Counter[int] = Counter()
        for r, group in groupby(sorted(idx.witnesses([word], 1)), key=idx.row):
            if r in blocked:
                continue
            candidates = set()
            for p in group:
                a, b = self.writer.links.window(p, 1)
                candidates.update(self.blocked.intersection(idx.text[a:b]))
            votes.update(candidates)
        return votes

    def project(self, echo: Words) -> Path:
        """Try the intermediate origins on new rows, retaining all evidence."""
        origins = self.first(echo)
        idx = self.index
        excluded = set(idx.encode(echo))
        best: dict[str, Choice] = {}
        taken: dict[str, dict[str, int]] = defaultdict(dict)
        score: dict[int, float] = defaultdict(float)
        dissimilar: dict[int, float] = defaultdict(float)
        letters: Counter[int] = Counter()
        for word, uses in origins.links.items():
            text = idx.words[word]
            matches = triples(text)
            for code in self.targets.keys() - excluded:
                letters[code] += uses * len(matches & triples(idx.words[code]))
            for k, count in self.second(word, origins.rows).items():
                if k in excluded:
                    continue
                value = count * uses / idx.frequency(word)
                taken[idx.words[k]][text] = count
                score[k] += value
                if matches.isdisjoint(triples(idx.words[k])):
                    dissimilar[k] += value
        take = self.writer.rank.take
        for k, count in letters.items():
            take(best, "letters", self.targets[k], count)
        for k, total in score.items():
            key = self.targets[k]
            item = self.writer.options.options[key]
            scale = sqrt(1 + item.size)
            take(best, "through", key, total * item.normal / scale)
            take(best, "independent", key, dissimilar[k] * item.normal / scale)
            take(best, "no_role", key, total / scale)
            take(best, "change", key, total * item.displaced[0] / scale)
        return Path(
            len(origins.rows),
            origins.left,
            {idx.words[k]: v for k, v in origins.links.items()},
            {rule: taken[item.word[0]] for rule, item in best.items()},
            best,
        )
