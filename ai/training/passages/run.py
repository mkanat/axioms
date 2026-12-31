"""Use earlier, still-masked document rows as additional aligned positions."""

from __future__ import annotations

import argparse
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from fractions import Fraction
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.corpus.prepare import number as stable_number

if TYPE_CHECKING:
    from collections.abc import Iterator

type Frame = tuple[str, str, str, str]
type Entry = tuple[str, str, str, str, int]
type Choices = set[str]
type Predictions = dict[str, Choices]

WIKI_LIMIT = 1_000_000


@dataclass
class Match:
    """Count only witnesses attaining the best simultaneous alignment."""

    strength: tuple[int, int] = (0, 0)
    counts: Counter[str] = field(default_factory=Counter)

    def observe(self, strength: tuple[int, int], mass: str) -> None:
        """Compare number of matching signed origins, then adjacent ones."""
        if strength > self.strength:
            self.strength = strength
            self.counts.clear()
        if strength == self.strength:
            self.counts[mass] += 1


def frame(words: list[str], i: int) -> Frame:
    """Keep missing origins distinct from real Masses."""
    return (
        words[i - 2] if i >= 2 else "",
        words[i - 1] if i >= 1 else "",
        words[i + 1] if i + 1 < len(words) else "",
        words[i + 2] if i + 2 < len(words) else "",
    )


def cells(query: Frame) -> set[tuple[int, str]]:
    """Signed target displacements relative to available origins."""
    return {(d, word) for d, word in zip((2, 1, -1, -2), query, strict=True) if word}


class Index:
    """Index alphabetic positions by their left and right origins."""

    def __init__(self) -> None:
        """Start with no observed origins."""
        self.left: dict[str, list[Entry]] = defaultdict(list)
        self.right: dict[str, list[Entry]] = defaultdict(list)
        self.frequency: Counter[str] = Counter()

    def add(self, words: list[str], number: int) -> None:
        """Store visible witnesses. A masked position still takes up space."""
        for i, word in enumerate(words):
            if not word.isalpha():
                continue
            a, left, right, b = frame(words, i)
            if left:
                self.left[left].append((a, right, b, word, number))
            if right:
                self.right[right].append((a, left, b, word, number))
            self.frequency[word] += 1

    def align(self, query: Frame, start: int | None = None) -> tuple[Match, Match]:
        """Find the strongest alignments in all rows and in a recent passage."""
        a, left, right, b = query
        full, recent = Match(), Match()
        for side, key, other in ((self.left, left, right), (self.right, right, left)):
            for aa, opposite, bb, word, number in side.get(key, ()):
                both = opposite == other and other != ""
                if both and side is self.right:
                    continue  # Count a two-sided witness exactly once.
                adjacent = 1 + both
                strength = (
                    adjacent + (a == aa and a != "") + (b == bb and b != ""),
                    adjacent,
                )
                if strength >= full.strength:
                    full.observe(strength, word)
                if (
                    start is not None
                    and number >= start
                    and strength >= recent.strength
                ):
                    recent.observe(strength, word)
        return full, recent


def winners(counts: Counter[str]) -> Choices:
    """Keep all equal decisions."""
    maximum = max(counts.values(), default=0)
    return {word for word, n in counts.items() if n == maximum}


def prefer(*sources: Match) -> Choices:
    """Break equal alignment strength in favor of the first source."""
    return winners(max(sources, key=lambda match: match.strength).counts)


def restrict(match: Match, eligible: Counter[str]) -> Choices:
    """Use training counts within an overlapping set of candidates."""
    return winners(Counter({w: n for w, n in match.counts.items() if eligible[w]}))


def agree(
    training: Match, document: Match, passage: Match, counts: Counter[str]
) -> Choices:
    """Ask for agreement between strongest *sets* before selecting winners."""
    shared = restrict(training, document.counts)
    if shared:
        return shared
    if document.strength >= training.strength:
        return prefer(passage, document)
    return restrict(training, counts) or winners(training.counts)


def scrambled(words: list[str], number: int) -> list[str]:
    """Preserve each row's visible vocabulary, counts, punctuation and hole."""
    indices = [i for i, w in enumerate(words) if w.isalpha()]
    permuted = sorted(
        indices, key=lambda i: hashlib.sha256(f"{number}/{i}".encode()).digest()
    )
    result = words.copy()
    for i, j in zip(indices, permuted, strict=True):
        result[i] = words[j]
    return result


def rows(root: Path, part: str) -> Iterator[tuple[str, list[str]]]:
    """Read a corpus in document order."""
    with (
        (root / f"{part}.ids").open(encoding="utf-8") as ids,
        (root / f"{part}.txt").open(encoding="utf-8") as lines,
    ):
        for doc, line in zip(ids, lines, strict=True):
            yield doc.strip(), line.casefold().split()


@dataclass
class History:
    """The visible document prefix and two controls, reset together."""

    width: int = 16
    document: Index = field(default_factory=Index)
    shuffled: Index = field(default_factory=Index)
    other: Index = field(default_factory=Index)
    triples: set[tuple[str, str, str]] = field(default_factory=set)
    positions: dict[str, set[tuple[int, str]]] = field(
        default_factory=lambda: defaultdict(set)
    )

    def add(self, words: list[str], number: int, decoy: tuple[str, list[str]]) -> None:
        """Advance the histories by exactly one row, with masks still in place."""
        self.triples.update(zip(words, words[1:], words[2:], strict=False))
        self.document.add(words, number)
        for i, word in enumerate(words):
            if word.isalpha():
                self.positions[word].update(cells(frame(words, i)))
        self.shuffled.add(scrambled(words, number), number)
        name, unrelated = decoy
        options = [i for i in range(1, len(unrelated) - 1) if unrelated[i].isalpha()]
        if "" in words and options:
            blank = options[stable_number(f"{name}/{number}") % len(options)]
            unrelated[blank] = ""
        self.other.add(unrelated, number)

    def independent(self, static: Match, query: Frame) -> Choices:
        """Count satisfied M cells, even if witnessed in different occurrences."""
        wanted = cells(query)
        support = Counter(
            {
                w: len(self.positions[w] & wanted)
                for w in static.counts
                if w in self.positions
            }
        )
        eligible = winners(support)
        return winners(
            Counter({w: n for w, n in static.counts.items() if w in eligible})
        )

    def predict(self, train: Index, query: Frame, number: int) -> Predictions:
        """No access to the answer, including its training frequency."""
        static, _ = train.align(query)
        start = number - self.width
        doc, passage = self.document.align(query, start)
        _, previous = self.document.align(query, number - 1)
        mixed, mixed_recent = self.shuffled.align(query, start)
        unrelated, unrelated_recent = self.other.align(query, start)
        pooled = (
            static.counts + doc.counts
            if static.strength == doc.strength
            else max((static, doc), key=lambda match: match.strength).counts
        )
        recurring = restrict(static, self.document.frequency) or winners(static.counts)
        return {
            "frequency": winners(self.document.frequency),
            "recurring": recurring,
            "sets": self.independent(static, query) or recurring,
            "joint": restrict(static, doc.counts) or recurring,
            "train": winners(static.counts),
            "pooled": winners(pooled),
            "previous": prefer(previous, static),
            "passage": prefer(passage, static),
            "document": prefer(doc, static),
            "nested": prefer(passage, doc, static),
            "agreement": agree(static, doc, passage, self.document.frequency),
            "shuffled": agree(static, mixed, mixed_recent, self.shuffled.frequency),
            "unrelated": agree(
                static, unrelated, unrelated_recent, self.other.frequency
            ),
        }


def groups(history: History, query: Frame, answer: str, frequency: int) -> list[str]:
    """Stratify after scoring by exposure and prior contiguous triples."""
    a, left, right, b = query
    repeated = any(
        t in history.triples
        for t in [(a, left, answer), (left, answer, right), (answer, right, b)]
        if all(t)
    )
    # Could any visible local triple fill this slot, before knowing the answer?
    slot = any(
        (a and a == aa) or right == rr
        for aa, rr, *_ in history.document.left.get(left, ())
    ) or any(b and b == bb for _, _, bb, _, _ in history.document.right.get(right, ()))
    labels = [
        "all",
        "witnessed slot" if slot else "new slot",
        "unseen" if not frequency else "1-10" if frequency <= 10 else "11+",
        "repeated triple" if repeated else "no repeated triple",
    ]
    if not frequency and history.document.frequency[answer]:
        labels.append("unseen but visible")
    return labels


class Results:
    """Top-one credit with equal shares for ties."""

    def __init__(self) -> None:
        """Accumulate credits and paired changes."""
        self.counts: Counter[str] = Counter()
        self.total: dict[str, dict[str, Fraction]] = defaultdict(
            lambda: defaultdict(Fraction)
        )
        self.gains: dict[str, Fraction] = defaultdict(Fraction)
        self.outcomes: Counter[str] = Counter()

    def record(
        self, doc: str, answer: str, picks: Predictions, labels: list[str]
    ) -> Fraction:
        """Keep paired gains, losses and abstentions in the denominator."""
        scores = {
            k: Fraction(1, len(v)) if answer in v else Fraction()
            for k, v in picks.items()
        }
        for key in labels:
            self.counts[key] += 1
            for method, credit in scores.items():
                self.total[key][method] += credit
        diff = scores["agreement"] - scores["train"]
        if not picks["agreement"]:
            self.outcomes["abstentions"] += 1
        if len(picks["agreement"]) > 1:
            self.outcomes["ties"] += 1
        if scores["agreement"] == 1:
            self.outcomes["unique hits"] += 1
        if diff:
            self.outcomes["gains" if diff > 0 else "losses"] += 1
        self.gains[doc] += diff
        return diff

    def report(self) -> None:
        """Print sufficient aggregate counts to compare all methods."""
        print("group", "n", *self.total["all"], sep="\t")
        for key, column in self.total.items():
            print(
                key,
                self.counts[key],
                *(f"{float(n):.2f}" for n in column.values()),
                sep="\t",
            )
        print("Agreement outcomes", dict(self.outcomes))
        signs = Counter((x > 0) - (x < 0) for x in self.gains.values())
        print("Document gains, ties and losses", signs[1], signs[0], signs[-1])


def positions(path: Path) -> dict[int, int]:
    """Use only row and blank indices from the shared case file."""
    with path.open(encoding="utf-8") as cases:
        return {
            int(row): int(pos)
            for _, row, pos, _ in (line.split("\t") for line in cases)
        }


def training(root: Path) -> Index:
    """Keep entire training documents, stopping after a million WikiText tokens."""
    train = Index()
    tokens = 0
    documents: set[str] = set()
    for number, (doc, words) in enumerate(rows(root, "train")):
        if root.name == "wiki" and tokens >= WIKI_LIMIT and doc not in documents:
            break
        train.add(words, number)
        documents.add(doc)
        tokens += len(words)
    print("Training documents and tokens", len(documents), tokens)
    return train


def evaluate(root: Path, part: str, *, changes: bool) -> None:
    """Score every case before adding its incomplete row to history."""
    train = training(root)
    holes = positions(root / f"{part}.tsv")
    decoy = rows(root, "train")
    results = Results()
    previous, history = "", History()
    for number, (doc, words) in enumerate(rows(root, part)):
        if doc != previous:
            previous, history = doc, History(width=2 if root.name == "wiki" else 16)
        if number in holes:
            i = holes[number]
            answer, words[i] = words[i], ""
            query = frame(words, i)
            picks = history.predict(train, query, number)
            labels = groups(history, query, answer, train.frequency[answer])
            diff = results.record(doc, answer, picks, labels)
            if changes and diff:
                print(
                    doc,
                    number,
                    labels[1:],
                    *query[:2],
                    f"[{answer}]",
                    *query[2:],
                    sorted(picks["train"]),
                    "->",
                    sorted(picks["agreement"]),
                )
        history.add(words, number, next(decoy))
    print(root.name, part, "credit per method")
    results.report()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", choices=["brown", "books", "wiki"])
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("--changes", action="store_true", help="Show gains and losses.")
    args = parser.parse_args()
    evaluate(Path("tmp/symbols") / args.corpus, args.split, changes=args.changes)
