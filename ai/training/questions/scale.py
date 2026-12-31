"""Check the same return rule on independent books and increasing position counts."""

from __future__ import annotations

import argparse
import csv
import re
from collections import Counter, defaultdict
from fractions import Fraction
from statistics import mean
from typing import TYPE_CHECKING, NamedTuple, override

from ai.training.corpus.overlap import excluded
from ai.training.corpus.prepare import ROOT
from ai.training.questions.discover import rows
from ai.training.questions.panel import HERE, WORK, fingerprint, word
from ai.training.questions.positions import RULES, Matrix
from ai.training.questions.run import Observations
from ai.training.questions.score import scores

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.questions.panel import Words

PG = ROOT / "pg19"
MARK = re.compile(r"(?:^| )[.?!](?= |$)")
CUTS = (1_000_000, 10_000_000, 100_000_000, 1_000_000_000)
EXTRA = ("pooled", "fallback", "early")
METHODS = ("first", *RULES, *EXTRA)


def segments(line: str) -> Iterator[Words]:
    """Use complete period-ended stretches with the original eligibility filter."""
    start = 0
    for mark in MARK.finditer(line):
        if line[mark.end() - 1] == ".":
            words = tuple(line[start : mark.start()].casefold().split())
            if 3 <= len(words) <= 20 and all(map(word, words)):
                yield words
        start = mark.end()


class Case(NamedTuple):
    """An independent position query and the reference digest used only for scoring."""

    uid: str
    book: str
    offset: int
    question: Words
    expected: str


def collect(book: Observations) -> list[Case]:
    """Reuse the fresh panel, then independently displace exactly one Mass per row."""
    items = [
        Case(q.row["uid"], "tatoeba", 0, tuple(q.row["source"].casefold().split()), q.a)
        for q in scores("fresh")
        if q.accepted and q.row["direction"] == "tell"
    ]
    bad = excluded("test")
    seen = set()
    counts = Counter[str]()
    with (
        (PG / "test.ids").open(encoding="utf-8") as ids,
        (PG / "test.txt").open(encoding="utf-8") as text,
    ):
        for i, (doc, line) in enumerate(zip(ids, text, strict=True)):
            name = doc.strip()
            if name in bad:
                continue
            for j, w in enumerate(segments(line)):
                counts["eligible"] += 1
                if w in seen:
                    continue
                seen.add(w)
                counts["distinct"] += 1
                indices = [p for p, s in enumerate(w) if s in book.mobile]
                if len(indices) != 1:
                    continue
                p = indices[0]
                h = w[p]
                if p in {0, len(w) - 1} or h in book.ends or h == book.add:
                    continue
                counts["displaced"] += 1
                moved = (h, *w[:p], *w[p + 1 :], "?")
                items.append(
                    Case(f"book-{i}-{j}", name, p, moved, fingerprint((*w, ".")))
                )
    print(dict(counts), flush=True)
    return items


def role_support(counts: Counter[int]) -> Fraction:
    """Compare +1 to the greatest positive-distance count in a pooled column."""
    return Fraction(counts[1], max(counts.values(), default=1))


class JointMatrix(Matrix):
    """Hold the individual Masses fixed at the two ends of a movement."""

    def __init__(self, questions: list[Words], book: Observations) -> None:
        """Use a single possible origin for all words selected for displacement."""
        super().__init__(questions, train=False)
        self.movers = book.mobile - book.ends - {book.add}
        self.left: dict[str, Counter[int]] = {k: Counter() for k in self.index}
        self.right: dict[str, Counter[int]] = {k: Counter() for k in self.index}

    @override
    def observe(self, words: Words) -> None:
        """Count offsets from either the actual mover or any of its peers."""
        super().observe(words)
        for i, mover in enumerate(words):
            if mover not in self.movers:
                continue
            for j in range(i):
                if words[j] in self.left:
                    self.left[words[j]][i - j] += 1
            for j in range(i + 1, len(words)):
                if words[j] in self.right:
                    self.right[words[j]][j - i] += 1

    @override
    def acquired(self, left: str, h: str, right: str, rule: str) -> Fraction:
        """Replace the two columns jointly or only when each one is empty."""
        if rule == "pooled":
            return role_support(self.left[left]) + role_support(self.right[right])
        if rule == "fallback":
            return role_support(self.index[left][h] or self.left[left]) + role_support(
                self.index[h][right] or self.right[right]
            )
        return super().acquired(left, h, right, rule)

    @override
    def restore(self, question: Words, book: Observations, rule: str) -> Words:
        """Try breaking ties at the earliest position without rightward evidence."""
        if rule != "early":
            return super().restore(question, book, rule)
        options = self.openings(question, book, "peak")
        p = -max((delta, minus) for delta, _, minus in options)[1]
        rest = question[1:-1]
        return (*rest[:p], question[0], *rest[p:], ".")


def checkpoint(
    items: list[Case],
    table: Matrix,
    book: Observations,
    name: str,
    snapshot: tuple[int, int, int],
) -> None:
    """Save a correctness flag for each item and method before removing repeats."""
    total, statements, books = snapshot
    print(name, total, statements, books, flush=True)
    with (WORK / f"checkpoint-{name}.tsv").open("w", encoding="utf-8") as file:
        file.write(f"{name}\t{total}\t{statements}\t{books}\n")
        for item in items:
            w = item.question
            options: list[Words] = [(w[1], w[0], *w[2:-1], ".")]
            options.extend(table.restore(w, book, rule) for rule in (*RULES, *EXTRA))
            flags = ["1" if fingerprint(v) == item.expected else "0" for v in options]
            file.write("\t".join([item.uid, *flags]) + "\n")


def stream(items: list[Case], book: Observations) -> None:
    """Accumulate the same columns over nested samples, stopping at book boundaries."""
    questions = [q.question for q in items]
    possible: dict[Words, set[str]] = defaultdict(set)
    for case in items:
        h, *w = case.question[:-1]
        for i in range(1, len(w)):
            possible[(*w[:i], h, *w[i:])].add(case.uid)
    copies = set()
    table = JointMatrix(questions, book)
    n = 0
    for w, _ in rows(".", "full"):
        n += 1
        table.observe(w)
        if w in possible:
            copies.update(possible[w])
    checkpoint(items, table, book, "tatoeba", (0, n, 0))
    table = JointMatrix(questions, book)
    total = n = books = cut = 0
    old = ""
    with (
        (PG / "train.ids").open(encoding="utf-8") as ids,
        (PG / "train.txt").open(encoding="utf-8") as text,
    ):
        for doc, line in zip(ids, text, strict=True):
            if doc != old:
                if cut < len(CUTS) and total >= CUTS[cut]:
                    checkpoint(items, table, book, str(CUTS[cut]), (total, n, books))
                    cut += 1
                books += 1
                old = doc
            total += line.count(" ") + 1
            for w in segments(line):
                n += 1
                table.observe(w)
                if w in possible:
                    copies.update(possible[w])
    checkpoint(items, table, book, "all", (total, n, books))
    (WORK / "repeats.txt").write_text(
        "\n".join(sorted(copies)) + "\n", encoding="utf-8"
    )


type Group = dict[str, list[list[int]]]


def books() -> Group:
    """Start an empty grouping by held-out document."""
    return defaultdict(list)


def paired(results: dict[str, Group]) -> None:
    """Compare each alternative to the full positive-peak rule within each book."""
    reference = results["all"]
    main = METHODS.index("peak")
    with (HERE / "scale-paired.tsv").open("w", encoding="utf-8", newline="") as file:
        output = csv.writer(file, delimiter="\t", lineterminator="\n")
        output.writerow(
            [
                "source",
                "alternative",
                "peak_only",
                "other_only",
                "books_better",
                "books_same",
                "books_worse",
                "mean_gain",
            ]
        )
        for source, data in results.items():
            for i, method in enumerate(METHODS):
                if (source == "all") == (method == "peak"):
                    continue
                margins: list[float] = []
                counts = Counter[int]()
                for doc, baseline in reference.items():
                    differences = [
                        a[main] - b[i] for a, b in zip(baseline, data[doc], strict=True)
                    ]
                    margins.append(mean(differences))
                    counts.update(differences)
                output.writerow(
                    [
                        source,
                        method,
                        counts[1],
                        counts[-1],
                        sum(d > 0 for d in margins),
                        margins.count(0),
                        sum(d < 0 for d in margins),
                        f"{mean(margins):.6f}",
                    ]
                )


def summarize(items: list[Case]) -> None:
    """Use one constant set of rows across the entire curve."""
    repeats = set((WORK / "repeats.txt").read_text(encoding="utf-8").split())
    results = []
    groups: dict[str, Group] = {}
    for k in ["tatoeba", *map(str, CUTS), "all"]:
        buckets: dict[str, Group] = defaultdict(books)
        with (WORK / f"checkpoint-{k}.tsv").open(encoding="utf-8") as file:
            meta = file.readline().split()
            for q, line in zip(items, file, strict=True):
                uid, *flags = line.split()
                if q.uid != uid or len(flags) != len(METHODS):
                    raise ValueError("Unpaired result")
                values = list(map(int, flags))
                if q.book == "tatoeba":
                    buckets["fresh"][q.book].append(values)
                    if q.uid not in repeats:
                        buckets["fresh_clean"][q.book].append(values)
                elif q.uid not in repeats:
                    buckets["books"][q.book].append(values)
                    buckets["one" if q.offset == 1 else "longer"][q.book].append(values)
        groups[k] = buckets["books"]
        for label, by_book in buckets.items():
            n = sum(map(len, by_book.values()))
            totals = [
                sum(row[i] for group in by_book.values() for row in group)
                for i in range(len(METHODS))
            ]
            results.append([*meta, label, len(by_book), n, *totals])
            if label == "books":
                avg = [
                    mean(mean(r[i] for r in g) for g in by_book.values())
                    for i in range(len(METHODS))
                ]
                results.append(
                    [*meta, "book_mean", len(by_book), n, *(f"{v:.6f}" for v in avg)]
                )
    paired(groups)
    with (HERE / "scale.tsv").open("w", encoding="utf-8", newline="") as file:
        output = csv.writer(file, delimiter="\t", lineterminator="\n")
        output.writerow(
            [
                "source",
                "pg_tokens",
                "statements",
                "train_books",
                "sample",
                "documents",
                "n",
                *METHODS,
            ]
        )
        output.writerows(results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--summarize", action="store_true")
    args = parser.parse_args()
    observations = Observations("full")
    queries = collect(observations)
    if not args.summarize:
        stream(queries, observations)
    summarize(queries)
