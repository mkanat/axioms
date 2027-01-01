"""Independently reconstruct the PG-19 learned placement inventories.

Run from the repository root with the prepared PG-19 corpus and the saved
reciprocal maps. Only corpus and placement artifacts are read.
"""

from __future__ import annotations

import csv
from bisect import bisect_right
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import accumulate, pairwise
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

HERE = Path(__file__).parent
BOOKS = Path("tmp/symbols/pg19")
SCALE = HERE.parent / "scale"
MILLIONS = (1, 10, 100)
CUTS = tuple(n * 10**6 for n in MILLIONS)
EXPECTED_CUTS = (1_000_111, 10_000_071, 100_000_002)


class Book(NamedTuple):
    """Metadata for one prepared book in the published corpus order."""

    doc: str
    rows: int
    tokens: int
    hash: str


class Match(NamedTuple):
    """One directed mapping from the frozen reciprocal table."""

    b: str
    count_a: int
    count_b: int
    frames_a: int
    frames_b: int
    shared: int
    union: int

    def reverse(self, a: str) -> Match:
        """Use the same evidence with the endpoints interchanged."""
        return Match(
            a,
            self.count_b,
            self.count_a,
            self.frames_b,
            self.frames_a,
            self.shared,
            self.union,
        )


class Placement(NamedTuple):
    """The case-sensitive corpus position and its novelty category."""

    priority: bytes
    doc: str
    row: int
    slot: int
    words: list[str]
    new: int


def digest(text: str) -> bytes:
    """Compare SHA-256 order using raw bytes."""
    return sha256(text.encode("utf-8")).digest()


def table(path: Path) -> list[dict[str, str]]:
    """Read a saved TSV in its column order."""
    with path.open(encoding="utf-8", newline="") as src:
        return list(csv.DictReader(src, delimiter="\t"))


def verify_rows(name: str, expected: Iterable[tuple[str, ...]]) -> None:
    """Compare all rows and show the first missing and unexpected entries."""
    want = Counter(expected)
    have = Counter(tuple(row.values()) for row in table(HERE / f"{name}.tsv"))
    if have != want:
        raise ValueError(
            (name, list((want - have).items())[:2], list((have - want).items())[:2])
        )


def mappings() -> dict[int, dict[str, Match]]:
    """Check the saved thresholds and expand each unordered pair twice."""
    result: dict[int, dict[str, Match]] = {}
    for tier, millions in enumerate(MILLIONS):
        suffix = "" if millions == 100 else str(millions)
        rules: dict[str, Match] = {}
        for row in table(SCALE / f"mutual{suffix}.tsv"):
            a = row["A"]
            b = row["B"]
            match = Match(b, *(int(v) for v in tuple(row.values())[2:]))
            if (
                a == b
                or a in rules
                or b in rules
                or any(not word.islower() or not word.isalpha() for word in (a, b))
            ):
                raise ValueError(("saved reciprocal identity", millions, row))
            if (
                match.shared < 100
                or match.shared * 10 < match.union
                or match.frames_a + match.frames_b - match.shared != match.union
            ):
                raise ValueError(("saved reciprocal support", millions, row))
            rules[a] = match
            rules[b] = match.reverse(a)
        result[tier] = rules
    return result


def book_lists() -> tuple[list[Book], list[Book]]:
    """Select whole held titles after the cutoff, disjoint from the other panels."""
    ledger = table(BOOKS / "books.tsv")
    for field in ("id", "sha256"):
        if len({row[field] for row in ledger}) != len(ledger):
            raise ValueError(("duplicate corpus book", field))
    train = [
        Book(r["id"], int(r["rows"]), int(r["tokens"]), r["sha256"])
        for r in ledger
        if r["split"] == "train"
    ]
    starts = list(accumulate((b.tokens for b in train), initial=0))[:-1]
    eligible = [
        book for book, start in zip(train, starts, strict=True) if start >= 200_000_000
    ]
    eligible.sort(key=lambda book: digest(f"next-book/{book.doc}"))
    panel = eligible[2000:4000]
    prior_books = {book.doc for book in eligible[:2000] + eligible[5000:7000]}
    prefix = [
        book for book, start in zip(train, starts, strict=True) if start < CUTS[-1]
    ]
    prior_books.update(book.doc for book in prefix)
    if len(panel) != 2000 or prior_books & {b.doc for b in panel}:
        raise ValueError("held-book separation")
    return prefix, panel


def training_rows(books: list[Book]) -> Iterator[list[str]]:
    """Verify each merged training row against its claimed source book."""
    with (
        (BOOKS / "train.txt").open(encoding="utf-8") as combined,
        (BOOKS / "train.ids").open(encoding="utf-8") as ids,
    ):
        for book in books:
            with (BOOKS / "parts" / book.doc).open(encoding="utf-8") as part:
                for row, line in enumerate(part):
                    if next(ids).strip() != book.doc or next(combined) != line:
                        raise ValueError(("merged training mismatch", book.doc, row))
                    yield line.split()


class Training:
    """Index directed bigrams once by their first eligible training tier."""

    def __init__(self, rules: dict[int, dict[str, Match]], books: list[Book]) -> None:
        """Verify the merged corpus against parts and count exact prefix evidence."""
        self.paragraphs: set[str] = set()
        self.edges: dict[tuple[str, str], int] = {}
        frames: dict[str, dict[tuple[str, str], int]] = defaultdict(dict)
        occurrences: Counter[tuple[str, int]] = Counter()
        targets = {a for mapping in rules.values() for a in mapping}
        processed = 0
        cutoffs: list[int] = []
        for words in training_rows(books):
            tier = bisect_right(CUTS, processed)
            if 6 <= len(words) <= 45:
                self.paragraphs.add(" ".join(words))
            for edge in pairwise(words):
                if edge[0] in targets or edge[1] in targets:
                    self.edges.setdefault(edge, tier)
            for word in words:
                if word in targets:
                    occurrences[(word, tier)] += 1
            for left, center, right in zip(words, words[1:], words[2:], strict=False):
                if center in targets:
                    frames[center].setdefault((left, right), tier)
            processed += len(words)
            if processed >= CUTS[tier]:
                cutoffs.append(processed)
            if processed >= CUTS[-1]:
                break
        if tuple(cutoffs) != EXPECTED_CUTS:
            raise ValueError(("prefix endpoints", cutoffs))
        check_training_evidence(rules, frames, occurrences)
        print(
            f"Training: {len(books)} books, cutoffs {cutoffs}, {len(self.edges)} directed bigrams indexed",
            flush=True,
        )

    def novelty(self, left: str, b: str, right: str, tier: int) -> int:
        """Count the directed edges first observed after the requested tier."""
        unseen = len(MILLIONS)
        return (self.edges.get((left, b), unseen) > tier) + (
            self.edges.get((b, right), unseen) > tier
        )


def check_training_evidence(
    rules: dict[int, dict[str, Match]],
    frames: dict[str, dict[tuple[str, str], int]],
    occurrences: Counter[tuple[str, int]],
) -> None:
    """Verify prefix frequencies and frame-set arithmetic for every saved pair."""
    for tier, mapping in rules.items():
        supports = {
            a: {pair for pair, first in frames[a].items() if first <= tier}
            for a in mapping
        }
        for a, match in mapping.items():
            b = match.b
            count_a = sum(occurrences[(a, t)] for t in range(tier + 1))
            count_b = sum(occurrences[(b, t)] for t in range(tier + 1))
            shared = len(supports[a] & supports[b])
            union = len(supports[a]) + len(supports[b]) - shared
            actual = Match(
                b, count_a, count_b, len(supports[a]), len(supports[b]), shared, union
            )
            if actual != match:
                raise ValueError(
                    ("saved reciprocal evidence", MILLIONS[tier], a, actual, match)
                )


def read_book(book: Book) -> list[str]:
    """Verify the exact bytes and paragraph count against the PG-19 ledger."""
    raw = (BOOKS / "parts" / book.doc).read_bytes()
    rows = raw.decode("utf-8").splitlines()
    if sha256(raw).hexdigest() != book.hash or len(rows) != book.rows:
        raise ValueError(("held corpus ledger", book.doc))
    return rows


class Held:
    """Audit initial eligibility, coverage and selected questions on held books."""

    def __init__(self, rules: dict[int, dict[str, Match]]) -> None:
        """Index the saved maps by their eligible held source token."""
        self.rules = rules
        self.by_source: dict[str, list[tuple[int, Match]]] = defaultdict(list)
        for tier, mapping in rules.items():
            for a, match in mapping.items():
                self.by_source[a].append((tier, match))
        self.counts: Counter[tuple[int, str, int]] = Counter()
        self.best: dict[tuple[int, str, str], Placement] = {}

    def consider(self, tier: int, a: str, use: Placement) -> None:
        """Minimize the common placement digest in each applicable population."""
        keys = [(tier, "source", a)]
        if MILLIONS[tier] == 100:
            keys.append((tier, "book", use.doc))
            if use.new == 2:
                keys.append((tier, "both", a))
        for key in keys:
            current = self.best.get(key)
            if current is None or use.priority < current.priority:
                self.best[key] = use

    def scan(self, train: Training, books: list[Book]) -> None:
        """Count every eligible held slot and each destination's new adjacencies."""
        base: Counter[str] = Counter(books=len(books))
        for book in books:
            total = 0
            for row, line in enumerate(read_book(book)):
                base["rows"] += 1
                words = line.split()
                total += len(words)
                if (
                    not 6 <= len(words) <= 45
                    or words[-1] not in {".", "!", "?"}
                    or not words[0][0].isupper()
                ):
                    continue
                paragraph = " ".join(words)
                if paragraph in train.paragraphs:
                    base["repeat"] += 1
                    continue
                train.paragraphs.add(paragraph)
                base["eligible_rows"] += 1
                for slot, a in enumerate(words[1:-1], 1):
                    if not a.islower() or not a.isalpha():
                        continue
                    base["slots"] += 1
                    for tier, match in self.by_source.get(a, ()):
                        n = train.novelty(
                            words[slot - 1], match.b, words[slot + 1], tier
                        )
                        self.counts[(tier, a, n)] += 1
                        if n:
                            priority = digest(f"first/{book.doc}/{row}/{slot}")
                            self.consider(
                                tier,
                                a,
                                Placement(priority, book.doc, row, slot, words, n),
                            )
            if total != book.tokens:
                raise ValueError(("held token count", book.doc, total, book.tokens))
        verify_rows("base", ((key, str(n)) for key, n in base.items()))
        print(
            f"Held: {base['books']} books, {base['rows']} paragraphs, {base['repeat']} repeats, {base['eligible_rows']} eligible paragraphs, {base['slots']} lowercase internal slots",
            flush=True,
        )

    def verify(self) -> None:
        """Reproduce every coverage, question and unchanged-control record."""
        coverage = []
        for tier, rules in self.rules.items():
            for a, match in rules.items():
                coverage.append(
                    tuple(
                        map(
                            str,
                            (
                                MILLIONS[tier],
                                a,
                                match.b,
                                *(self.counts[(tier, a, n)] for n in range(3)),
                            ),
                        )
                    )
                )
        verify_rows("coverage", coverage)
        questions = []
        controls: set[str] = set()
        assigned: Counter[tuple[int, str]] = Counter()
        for (tier, group, _), use in self.best.items():
            a = use.words[use.slot]
            match = self.rules[tier][a]
            prefix, suffix = use.words[: use.slot], use.words[use.slot + 1 :]
            question = digest(" ".join((*prefix, f"[[{match.b}]]", *suffix))).hex()[:20]
            controls.add(digest(" ".join((*prefix, f"[[{a}]]", *suffix))).hex()[:20])
            questions.append(
                tuple(
                    map(
                        str,
                        (
                            MILLIONS[tier],
                            group,
                            use.doc,
                            use.row,
                            use.slot,
                            a,
                            match.b,
                            match.shared,
                            match.union,
                            use.new,
                            question,
                        ),
                    )
                )
            )
            assigned[(MILLIONS[tier], group)] += 1
        verify_rows("questions", questions)
        shown = {row[-1] for row in questions}
        control_order = sorted(
            controls - shown, key=lambda key: digest(f"book-check/{key}")
        )[:150]
        if (HERE / "controls.txt").read_text().split() != control_order:
            raise ValueError("unchanged control sample")
        print(
            f"Verified {len(coverage)} coverage rows, {len(questions)} questions, {len(shown)} distinct changed displays, {len(control_order)} controls"
        )
        for tier, millions in enumerate(MILLIONS):
            novelty = [
                sum(
                    n
                    for (t, _, status), n in self.counts.items()
                    if t == tier and status == i
                )
                for i in range(3)
            ]
            groups = {group: n for (m, group), n in assigned.items() if m == millions}
            print(
                f"{millions}M: {len(self.rules[tier]) // 2} pairs, old / one / two sides {novelty}, designated {groups}"
            )


def main() -> None:
    """Run the corpus audit against every saved placement artifact."""
    rules = mappings()
    training, panel = book_lists()
    evidence = Training(rules, training)
    held = Held(rules)
    held.scan(evidence, panel)
    held.verify()


if __name__ == "__main__":
    main()
