"""Use exchanges of Collections to revisit divisions between letters."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from itertools import accumulate, pairwise
from typing import TYPE_CHECKING

from ai.training.unspaced_rewrite.learn import PARTS, Source, digest, read
from ai.training.wordspaces.run import Counts

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.rephrase.exchanges import Exchange, Words

type Votes = dict[str, Counter[int]]
type Divisions = dict[str, int]
METHODS = ("again", "raw", "once", "short", "mass", "adjacent", "reverse")


def positions(exchanges: Iterable[Exchange]) -> Votes:
    """Find shorter units retained at either edge of a varying interval."""
    votes: Votes = defaultdict(Counter)
    for pair in exchanges:
        # Exclude intervals deliberately expanded with an unchanged word.
        if pair.x[0] == pair.y[0] or pair.x[-1] == pair.y[-1]:
            continue
        for p in (pair, pair.flip()):
            if len(p.y) > 1:
                left, prefix = p.x[0], p.y[0]
                if left.startswith(prefix):
                    votes[left][len(prefix)] += p.frames
                right, suffix = p.x[-1], p.y[-1]
                if right.endswith(suffix):
                    votes[right][len(right) - len(suffix)] += p.frames
    return votes


def choices(
    votes: Votes,
    frequency: Counter[str],
    alone: set[str],
    adjacent: Counter[tuple[str, str]],
) -> dict[str, Divisions]:
    """Compare the proposed cuts with rules that omit one piece of evidence."""
    answers: dict[str, Divisions] = {key: {} for key in METHODS}
    for word, count in frequency.items():
        local: dict[str, tuple[int, int]] = {}
        cuts = votes.get(word, Counter())
        for i in range(1, len(word)):
            a, b = word[:i], word[i:]
            occurrences = min(frequency[a], frequency[b])
            independent = (i > 1 or a in alone) and (len(b) > 1 or b in alone)
            strong = occurrences >= 3 * count
            trials = {
                "raw": cuts[i],
                "once": cuts[i] if independent and occurrences >= count else 0,
                "short": cuts[i] if strong else 0,
            }
            if strong and independent:
                trials.update(
                    again=cuts[i],
                    mass=occurrences,
                    adjacent=occurrences if adjacent[(a, b)] >= 3 else 0,
                    reverse=cuts[len(b)],
                )
            for method, strength in trials.items():
                if strength and (strength, i) > local.get(method, (0, 0)):
                    local[method] = strength, i
        for method, (_, i) in local.items():
            answers[method][word] = i
    return answers


def derive(part: str) -> dict[str, Divisions]:
    """Count each fragment on inferred training rows without supplied spaces."""
    source = Source("inferred", part)
    votes = positions(p for p, _ in read(source))
    frequency: Counter[str] = Counter()
    alone: set[str] = set()
    adjacent: Counter[tuple[str, str]] = Counter()
    for row in source.rows("train"):
        frequency.update(row)
        if len(row) == 1:
            alone.add(row[0])
    for row in source.rows("train"):
        for a, b in pairwise(row):
            if a + b in frequency:
                adjacent[(a, b)] += 1
    return choices(votes, frequency, alone, adjacent)


def revised(row: Iterable[str], divisions: Divisions) -> Iterator[str]:
    """Keep every original letter and apply at most one decision per old unit."""
    for token in row:
        if (cut := divisions.get(token.lower())) is not None:
            yield token[:cut]
            yield token[cut:]
        else:
            yield token


def save(part: str) -> None:
    """Keep all candidate rules on disk and prepare the selected second pass."""
    source = Source("inferred", part)
    target = Source("again", part)
    folder = target.folder()
    folder.mkdir(parents=True, exist_ok=True)
    all_cuts = derive(part)
    for name, mapping in all_cuts.items():
        path = folder / f"{name}.cuts"
        with path.open("w", encoding="ascii") as out:
            for word, cut in sorted(mapping.items()):
                print(word, cut, file=out)
        print(path, len(mapping), digest(path))
    for panel in ("train", "dev", "test"):
        path = target.path(panel)
        with path.open("w", encoding="ascii") as out:
            for line in source.lines(panel):
                print(" ".join(revised(line.split(), all_cuts["again"])), file=out)
        print(path, digest(path))


def load(part: str, rule: str) -> Divisions:
    """Retrieve a mapping learned exclusively from training."""
    path = Source("again", part).folder() / f"{rule}.cuts"
    with path.open(encoding="ascii") as lines:
        return {word: int(i) for word, i in map(str.split, lines)}


def edges(row: Words) -> list[int]:
    """Include the start and end for exact intervals."""
    return list(accumulate(map(len, row), initial=0))


def score(part: str, panel: str) -> None:
    """Compare entire rows, interior gaps and the exact spans of words."""
    actual = Source("given", part)
    inferred = Source("inferred", part)
    rules: dict[str, Divisions] = {"original": {}}
    rules.update({x: load(part, x) for x in METHODS})
    gaps = {x: Counts() for x in rules}
    words = {x: Counts() for x in rules}
    exact: Counter[str] = Counter()
    gains: Counter[str] = Counter()
    losses: Counter[str] = Counter()
    total = 0
    for truth, row in zip(actual.rows(panel), inferred.rows(panel), strict=True):
        if "".join(truth) != "".join(row):
            raise ValueError("Unequal projected inputs")
        total += 1
        ref = edges(truth)
        marks, spans = set(ref[1:-1]), set(pairwise(ref))
        for method, changes in rules.items():
            answer = tuple(revised(row, changes))
            new = edges(answer)
            hits = len(spans.intersection(pairwise(new)))
            words[method].add(hits, len(answer), len(truth))
            gaps[method].add(
                len(marks.intersection(new[1:-1])), max(0, len(answer) - 1), len(marks)
            )
            exact[method] += answer == truth
            gains[method] += answer == truth and row != truth
            losses[method] += answer != truth and row == truth
    for name in rules:
        print(
            name,
            gaps[name].show(),
            words[name].show(),
            f"{exact[name]}/{total}",
            gains[name],
            losses[name],
            sep="\t",
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=["save", "dev", "test"])
    parser.add_argument("--part", choices=PARTS, default="full")
    args = parser.parse_args()
    if args.step == "save":
        save(args.part)
    else:
        score(args.part, args.step)
