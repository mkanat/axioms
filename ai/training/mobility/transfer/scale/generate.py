"""Compare signed immediate-neighbor transfer across nested PG-19 samples."""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.corpus.prepare import ROOT
from ai.training.mobility.pg19 import BROWN_MATCHES, TRAIN

if TYPE_CHECKING:
    from collections.abc import Iterator

OUT = Path("tmp/mobility-scale")
LIMITS = (1, 10, 100)


@dataclass(frozen=True)
class Slot:
    """A single occurrence in a held sentence."""

    doc: str
    row: int
    i: int
    tokens: list[str]

    @property
    def word(self) -> str:
        """The source Mass."""
        return self.tokens[self.i]

    @property
    def pair(self) -> tuple[str, str]:
        """Identify the held immediate neighbors."""
        return self.tokens[self.i - 1], self.tokens[self.i + 1]

    def replace(self, b: str) -> str:
        """Preserve every other token."""
        tokens = self.tokens.copy()
        tokens[self.i] = b
        return " ".join(tokens)


def held(vocab: set[str]) -> Iterator[Slot]:
    """Select occurrences before computing any suggestions."""
    folder = ROOT / "brown"
    docs = (folder / "test.ids").read_text().splitlines()
    for row, line in enumerate((folder / "test.txt").read_text().splitlines()):
        tokens = line.split()
        doc = docs[row]
        if (
            doc not in BROWN_MATCHES
            and 8 <= len(tokens) <= 30
            and tokens[0][0].isupper()
            and tokens[-1] == "."
        ):
            for i in range(1, len(tokens) - 1):
                if tokens[i] in vocab:
                    yield Slot(doc, row, i, tokens)


def vocabulary() -> set[str]:
    """Freeze the candidate words at the first checkpoint."""
    counts: Counter[str] = Counter()
    n = 0
    with TRAIN.open() as source:
        for line in source:
            tokens = line.split()
            counts.update(t for t in tokens if t.isalpha() and t.islower())
            n += len(tokens)
            if n >= 10**6:
                break
    return set(sorted(sorted(counts), key=counts.__getitem__, reverse=True)[:2048])


@dataclass(frozen=True)
class Choice:
    """All evidence for one training-only decision."""

    b: str
    shared: int
    size_a: int
    size_b: int
    count_a: int
    count_b: int


class Matrix:
    """Track neighbor sets and a separate lookup for held joint frames."""

    def __init__(self, words: set[str], slots: list[Slot]) -> None:
        """Keep signed and joint observations distinct."""
        self.rows: dict[str, set[str]] = {w: set() for w in sorted(words)}
        self.counts: Counter[str] = Counter()
        self.joint: dict[tuple[str, str], set[str]] = {s.pair: set() for s in slots}
        self.n = 0

    def observe(self, tokens: list[str]) -> None:
        """Record every neighbor within a paragraph, even near its edges."""
        self.n += len(tokens)
        for i, token in enumerate(tokens):
            row = self.rows.get(token)
            if row is None:
                continue
            self.counts[token] += 1
            if i:
                row.add("+" + tokens[i - 1])
            if i + 1 < len(tokens):
                row.add("-" + tokens[i + 1])
                if (
                    i
                    and (frame := self.joint.get((tokens[i - 1], tokens[i + 1])))
                    is not None
                ):
                    frame.add(token)

    def sight(self, slot: Slot, b: str) -> str:
        """Use only for diagnostics after deciding."""
        if b in self.joint[slot.pair]:
            return "joint"
        left, right = slot.pair
        return (
            "separate"
            if "+" + left in self.rows[b] and "-" + right in self.rows[b]
            else "new"
        )

    def choices(self) -> dict[str, dict[str, Choice]]:
        """Count shared positions by summing packed vectors of indicator bits."""
        words = list(self.rows)
        # Each position contributes one count to every row containing it.
        # Byte-align the counters, leaving enough room to avoid a carry.
        width = (max(map(len, self.rows.values())).bit_length() + 7) // 8
        columns: dict[str, int] = defaultdict(int)
        for j, row in enumerate(self.rows.values()):
            bit = 1 << (8 * j * width)
            for pos in row:
                columns[pos] |= bit
        best: dict[str, dict[str, Choice]] = defaultdict(dict)
        for i, a in enumerate(words):
            totals = sum(columns[pos] for pos in self.rows[a])
            packed = totals.to_bytes(len(words) * width, "little")
            for j, b in enumerate(words[i + 1 :], i + 1):
                overlap = int.from_bytes(packed[j * width : (j + 1) * width], "little")
                for x, y in ((a, b), (b, a)):
                    m, n = len(self.rows[x]), len(self.rows[y])
                    for rule in (
                        ("free", "band") if m <= 2 * n and n <= 2 * m else ("free",)
                    ):
                        old = best[x].get(rule)
                        if old is None or overlap > old.shared:
                            best[x][rule] = Choice(
                                y, overlap, m, n, self.counts[x], self.counts[y]
                            )
        return best


def run() -> None:
    """Save decisions and sighting classes for separate sampling and review."""
    OUT.mkdir(parents=True, exist_ok=True)
    words = vocabulary()
    slots = list(held(words))
    matrix = Matrix(words, slots)
    with TRAIN.open() as source:
        for limit in LIMITS:
            while matrix.n < limit * 10**6:
                matrix.observe(next(source).split())
            print(matrix.n, "tokens", len(slots), "held slots", flush=True)
            choices = matrix.choices()
            print(
                limit, "million", Counter(len(v) for v in choices.values()), flush=True
            )
            with (OUT / f"{limit}.jsonl").open("w") as stream:
                for slot in slots:
                    for rule, suggestion in choices[slot.word].items():
                        data = {
                            "row": slot.row,
                            "i": slot.i,
                            "doc": slot.doc,
                            "a": slot.word,
                            "rule": rule,
                            "sight": matrix.sight(slot, suggestion.b),
                            **asdict(suggestion),
                        }
                        print(json.dumps(data), file=stream)


if __name__ == "__main__":
    run()
