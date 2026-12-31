"""Test reciprocal Mobility constraints between two missing Masses."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from itertools import product
from pathlib import Path
from statistics import median
from sys import intern
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

type Pair = tuple[str, str]
type Triple = tuple[str, str, str]
type Profile = tuple[int, int, int]
type Domain = dict[str, Profile]

ROOT = Path("tmp/symbols")


@dataclass
class Best:
    """Keep every pair tied at the highest lexicographic score."""

    score: tuple[int, ...] = ()
    pairs: list[Pair] = field(default_factory=list)

    def offer(self, score: tuple[int, ...], x: str, y: str) -> None:
        """Update the whole winning set without materializing all pair scores."""
        if score > self.score:
            self.score = score
            self.pairs = [(x, y)]
        elif score == self.score:
            self.pairs.append((x, y))


class Links:
    """Best witnessed pairs, both globally and with one provisional Mass fixed."""

    def __init__(self):
        """Each endpoint needs only its best incident pairs, including ties."""
        self.first: dict[str, Best] = defaultdict(Best)
        self.second: dict[str, Best] = defaultdict(Best)
        self.best = Best()
        self.count = 0

    def add(self, score: tuple[int, ...], x: str, y: str) -> None:
        """Record one eligible directed link."""
        self.count += 1
        self.first[x].offer(score, x, y)
        self.second[y].offer(score, x, y)
        self.best.offer(score, x, y)

    def follow(self, initial: list[Pair]) -> Iterator[list[Pair]]:
        """Keep either endpoint and reconsider the other until nothing changes."""
        current = set(initial)
        while current:
            options = [self.first[x] for x, _ in current if x in self.first]
            options.extend(self.second[y] for _, y in current if y in self.second)
            if not options:
                return
            top = max(board.score for board in options)
            new = {
                pair for board in options if board.score == top for pair in board.pairs
            }
            # After the first update, the current pairs are themselves eligible.
            # Each change raises the score or adds a tie at the same score.
            if new == current:
                return
            yield sorted(new)
            current = new


def leaders(domain: Domain, *, rows: bool) -> list[str]:
    """Select independently, either using or skipping the same-row count."""
    start = 0 if rows else 1
    highest = max((p[start:] for p in domain.values()), default=())
    return [word for word, p in domain.items() if p[start:] == highest]


@dataclass
class Fills:
    """Domain of each blank, number of supported pairs and top choices."""

    first: Domain
    second: Domain
    joined: int
    choices: dict[str, list[Pair]]
    witnessed: int = 0
    changes: int = 0


class Matrix:
    """Index counts by signed distance and by two positions in one row."""

    def __init__(self, rows: Iterable[str]):
        """Retain punctuation as an origin. Only alphabetic candidates may fill holes."""
        self.columns: dict[int, dict[str, Counter[str]]] = {
            d: defaultdict(Counter) for d in (-2, -1, 1, 2)
        }
        self.triples = {gaps: Counter[Triple]() for gaps in ((1, 1), (1, 2), (2, 1))}
        self.words: set[str] = set()
        for row in rows:
            words = [intern(w) for w in row.casefold().split()]
            self.words.update(words)
            for d in (1, 2):
                for x, y in zip(words, words[d:], strict=False):
                    if y.isalpha():
                        self.columns[d][x][y] += 1
                    if x.isalpha():
                        self.columns[-d][y][x] += 1
            for (a, b), counts in self.triples.items():
                counts.update(zip(words, words[a:], words[a + b :], strict=False))

    def domain(self, left: str, right: str, a: int, b: int) -> Domain:
        """Require both signed positions. The two observations can be separate."""
        before = self.columns[a].get(left, Counter[str]())
        after = self.columns[-b].get(right, Counter[str]())
        same = self.triples[(a, b)]
        return {
            w: (
                same[(left, w, right)],
                min(before[w], after[w]),
                max(before[w], after[w]),
            )
            for w in before.keys() & after.keys()
        }

    def fill(self, left: str, middle: str, right: str) -> Fills:
        """Complete L _ _ R or L _ M _ R from the nearest visible origins."""
        d = 2 if middle else 1
        first = self.domain(left, middle or right, 1, 3 - d)
        second = self.domain(middle or left, right, 3 - d, 1)
        simple = list(product(leaders(first, rows=False), leaders(second, rows=False)))
        rows = list(product(leaders(first, rows=True), leaders(second, rows=True)))
        result = Fills(first, second, 0, {"columns": simple, "rows": rows})
        self.link((left, middle, right), result)
        return result

    def witnesses(self, frame: Triple, x: str, y: str) -> list[int]:
        """Count observations of the pair with each visible origin separately."""
        left, middle, right = frame
        d = 2 if middle else 1
        counts = [
            self.triples[(1, d)][(left, x, y)],
            self.triples[(d, 1)][(x, y, right)],
        ]
        if middle:
            counts.append(self.triples[(1, 1)][(x, middle, y)])
        return counts

    def link(self, frame: Triple, result: Fills) -> None:
        """Visit only partners in the required column. Score each pair once."""
        d = 2 if frame[1] else 1
        boards = {"reverse": Best(), "signed": Best()}
        links = Links()
        for x, a in result.first.items():
            for step, method in ((d, "signed"), (-d, "reverse")):
                # No partner can raise the weakest visible count. Only the
                # forward pass needs the full set for the alignment search.
                if step < 0 and boards[method].score and a[1] < boards[method].score[0]:
                    continue
                edges = self.columns[step].get(x, Counter[str]())
                partners = edges.keys() & result.second.keys()
                if step > 0:
                    result.joined += len(partners)
                for y in partners:
                    b = result.second[y]
                    counts = tuple(sorted((a[1], a[2], b[1], b[2], edges[y])))
                    boards[method].offer(counts, x, y)
                    if step < 0:
                        continue
                    evidence = self.witnesses(frame, x, y)
                    if any(evidence):
                        score = tuple(sorted((a[0], b[0], *evidence))) + counts
                        links.add(score, x, y)
        for method, board in boards.items():
            result.choices[method] = board.pairs or result.choices["columns"]
        rows = result.choices["rows"]
        updates = list(links.follow(rows))
        result.witnessed = links.count
        result.changes = len(updates)
        result.choices["update"] = updates[0] if updates else rows
        result.choices["fixed"] = updates[-1] if updates else rows
        result.choices["aligned"] = links.best.pairs or rows


@dataclass
class Trial:
    """One pair of masks, with training-overlap diagnostics for evaluation only."""

    doc: str
    line: int
    index: int
    frame: Triple
    answer: Pair
    known: bool
    admitted: bool
    corroborated: bool
    paired: bool
    repeated: bool
    cartesian: int
    joined: int
    witnessed: int
    changes: int
    choices: dict[str, list[Pair]]


def masks(source: Path, d: int) -> Iterator[tuple[str, int, int, tuple[str, ...]]]:
    """Keep the shared blank and mask a second internal alphabetic word."""
    for line in source.read_text(encoding="utf-8").splitlines():
        doc, number, position, text = line.split("\t")
        tokens = text.casefold().split()
        i = int(position)
        for j in (i + d, i - d):
            if 0 < j < len(tokens) - 1 and tokens[j].isalpha():
                start, end = sorted((i, j))
                yield doc, int(number), start, tuple(tokens[start - 1 : end + 2])
                break


def evaluate(matrix: Matrix, train: list[str], source: Path, d: int) -> Iterator[Trial]:
    """Classify unseen windows separately from unseen pairs at the given distance."""
    cases = list(masks(source, d))
    queries = {window for *_, window in cases}
    repeated: set[tuple[str, ...]] = set()
    for row in train:
        words = row.casefold().split()
        for i in range(len(words) - d - 2):
            window = tuple(words[i : i + d + 3])
            if window in queries:
                repeated.add(window)
    for doc, number, start, window in cases:
        frame = window[0], window[2] if d == 2 else "", window[-1]
        fills = matrix.fill(*frame)
        x, y = window[1], window[-2]
        admitted = x in fills.first and y in fills.second
        yield Trial(
            doc,
            number,
            start,
            frame,
            (x, y),
            x in matrix.words and y in matrix.words,
            admitted,
            admitted and any(matrix.witnesses(frame, x, y)),
            y in matrix.columns[d].get(x, Counter[str]()),
            window in repeated,
            len(fills.first) * len(fills.second),
            fills.joined,
            fills.witnessed,
            fills.changes,
            {name: sorted(pairs) for name, pairs in fills.choices.items()},
        )


def credit(choices: list[Pair], answer: Pair) -> tuple[float, float]:
    """Give tied pairs equal credit. Abstentions earn zero on both blanks."""
    if not choices:
        return 0.0, 0.0
    n = len(choices)
    tokens = sum((answer[0] == x) + (answer[1] == y) for x, y in choices)
    return (answer in choices) / n, tokens / n


def report(trials: list[Trial]) -> None:
    """Print counts and paired comparisons with common denominators."""
    covered = [t for t in trials if t.cartesian]
    print(
        "total, answered, joined, witnessed, median before/joined/witnessed",
        len(trials),
        len(covered),
        sum(t.joined > 0 for t in trials),
        sum(t.witnessed > 0 for t in trials),
        median(t.cartesian for t in covered) if covered else "-",
        median(t.joined for t in covered) if covered else "-",
        median(t.witnessed for t in covered) if covered else "-",
    )
    print(
        "both known, admitted, admitted + pair, corroborated, pair, repeated",
        sum(t.known for t in trials),
        sum(t.admitted for t in trials),
        sum(t.admitted and t.paired for t in trials),
        sum(t.corroborated for t in trials),
        sum(t.paired for t in trials),
        sum(t.repeated for t in trials),
    )
    print("changes among answered", sorted(Counter(t.changes for t in covered).items()))
    print(
        "fixed and aligned differ",
        sum(t.choices["fixed"] != t.choices["aligned"] for t in trials),
    )
    print("method ties exact tokens unseen-window-exact unseen-pair-exact gains losses")
    for method in trials[0].choices:
        baseline = "columns" if method in {"columns", "signed", "reverse"} else "rows"
        scores = [credit(t.choices[method], t.answer) for t in trials]
        changes = [
            exact - credit(t.choices[baseline], t.answer)[0]
            for t, (exact, _) in zip(trials, scores, strict=True)
        ]
        print(
            method,
            sum(len(t.choices[method]) > 1 for t in trials),
            sum(s[0] for s in scores),
            sum(s[1] for s in scores),
            sum(s[0] for t, s in zip(trials, scores, strict=True) if not t.repeated),
            sum(s[0] for t, s in zip(trials, scores, strict=True) if not t.paired),
            sum(c > 0 for c in changes),
            sum(c < 0 for c in changes),
        )


def main() -> None:
    """Run the two geometries separately on one train and held-out split."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", choices=("brown", "books"))
    parser.add_argument("split", choices=("dev", "test"))
    args = parser.parse_args()
    folder = ROOT / args.corpus
    train = (folder / "train.txt").read_text(encoding="utf-8").splitlines()
    matrix = Matrix(train)
    (ROOT / "joint").mkdir(exist_ok=True)
    for d in (1, 2):
        label = f"{args.corpus}-{args.split}-{d}"
        print(label)
        trials = list(evaluate(matrix, train, folder / f"{args.split}.tsv", d))
        report(trials)
        path = ROOT / "joint" / f"{label}.jsonl"
        with path.open("w", encoding="utf-8") as output:
            for trial in trials:
                print(json.dumps(vars(trial)), file=output)


if __name__ == "__main__":
    main()
