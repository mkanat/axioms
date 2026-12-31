"""Screen each book for repeated passages without consulting any predictions."""

from __future__ import annotations

import argparse
import hashlib
from array import array
from collections import defaultdict
from typing import TYPE_CHECKING

from ai.training.corpus.overlap import WIDTH, WORD, coverage
from ai.training.interval_end.collect import PG, WORK, books, training
from ai.training.interval_end.population import selection

if TYPE_CHECKING:
    from ai.training.corpus.overlap import Span


class Scan:
    """Locate 16-word blocks of B, retaining every location for duplicate blocks."""

    def __init__(self) -> None:
        """Build a separate representation that drops punctuation."""
        self.checks = {book: digest for _, book, _, _, digest in books()}
        self.ids: dict[str, int] = {}
        self.t: array[int] = array("I", [0])
        self.first: dict[int, int] = {}
        self.extra: dict[int, list[int]] = defaultdict(list)
        for name, _ in training():
            self.add(self.read(name))
        self.cut = len(self.t)

    def add(self, words: list[str]) -> None:
        """Keep prior evaluation books in this audit only."""
        pos = len(self.t)
        for w in words:
            self.t.append(self.ids.setdefault(w, len(self.ids) + 1))
        for i in range(pos, len(self.t) - WIDTH + 1, WIDTH):
            key = hash(tuple(self.t[i : i + WIDTH]))
            if key not in self.first:
                self.first[key] = i
            else:
                self.extra[key].append(i)
        self.t.append(0)

    def read(self, name: str) -> list[str]:
        """Check every tokenized source file against the training corpus ledger."""
        raw = (PG / "parts" / name).read_bytes()
        if hashlib.sha256(raw).hexdigest() != self.checks[name]:
            raise ValueError("Unexpected book content")
        return WORD.findall(raw.decode().casefold())

    def find(self, held: list[int]) -> list[Span]:
        """Extend every exact match. B book boundaries have code 0, unknown words -1."""
        result = []
        ends: dict[int, int] = {}
        t = self.t
        for i in range(len(held) - WIDTH + 1):
            block = held[i : i + WIDTH]
            key = hash(tuple(block))
            if key not in self.first:
                continue
            for j in (self.first[key], *self.extra.get(key, ())):
                if i < ends.get(i - j, 0) or t[j : j + WIDTH].tolist() != block:
                    continue
                left = 0
                while left < i and t[j - left - 1] == held[i - left - 1]:
                    left += 1
                right = WIDTH
                while i + right < len(held) and t[j + right] == held[i + right]:
                    right += 1
                ends[i - j] = i + right
                result.append((i - left, j - left, left + right))
        return result

    def run(self, panel: str) -> None:
        """Apply the same 1000-word / 256-word broad screen as the parent audit."""
        if panel != "dev":
            for split, name, *_ in books():
                if split in {"dev", "test"}:
                    self.add(self.read(name))
        if panel == "repeat":
            for name in selection("primary"):
                self.add(self.read(name))
        folder = WORK / panel
        folder.mkdir(exist_ok=True)
        with (folder / "overlap.tsv").open("w", encoding="utf-8") as f:
            for name in selection(panel):
                words = self.read(name)
                text = [self.ids.get(w, -1) for w in words]
                spans = self.find(text)
                size = max((n for _, _, n in spans), default=0)
                source = [s for s in spans if s[1] < self.cut]
                print(
                    name,
                    len(text),
                    coverage(spans, 0),
                    size,
                    coverage(source, 0),
                    max((n for _, _, n in source), default=0),
                    sep="\t",
                    file=f,
                    flush=True,
                )
                if panel != "dev":
                    self.add(words)


def screened(panel: str) -> list[str]:
    """Reject substantial repeats of training material, retaining every other book."""
    counts = (WORK / panel / "overlap.tsv").read_text(encoding="utf-8").splitlines()
    if [line.split()[0] for line in counts] != selection(panel):
        raise ValueError("Incomplete overlap scan")
    return [
        name
        for name, _, n, m, *_ in (s.split() for s in counts)
        if int(n) < 1000 and int(m) < 256
    ]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("panel", choices=("dev", "primary", "repeat"))
    chosen = parser.parse_args().panel
    Scan().run(chosen)
    print(len(screened(chosen)), "books retained")
