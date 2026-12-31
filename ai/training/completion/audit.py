"""Verify the new endings independently, including near copies and blind ratings."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import NamedTuple

from ai.training.completion.evaluate import key, longest, scores
from ai.training.completion.exchange import DIR, PANEL, endings
from ai.training.completion.index import ROOT, Index


def near(table: Index, words: list[int]) -> bool:
    """Find a whole training interval differing by at most one substitution."""
    # Every single-position change leaves one of the two endpoint triples.
    if len(words) < 6:
        raise ValueError("Two disjoint endpoint triples required")
    for offset in (0, len(words) - 3):
        triple = words[offset : offset + 3]
        for pos in table.witnesses(triple, 3):
            start = pos - 2 - offset
            actual = table.text[start : start + len(words)]
            if (
                len(actual) == len(words)
                and 0 not in actual
                and sum(x != y for x, y in zip(actual, words, strict=True)) <= 1
            ):
                return True
    return False


class Record(NamedTuple):
    """Fields in the study key."""

    first: int
    second: int
    overlap: int
    size: int
    run: int

    def check(self, table: Index, words: list[int], prompt: list[int]) -> None:
        """Trace each claimed opening, overlap and ending to actual positions."""
        if (
            len(words) != self.size
            or longest(table, words) != self.run
            or table.text[self.first] != prompt[-1]
        ):
            raise ValueError("Invalid continuation length or origin")
        if self.second < 0:
            if self.run != self.size or list(
                table.text[self.first + 1 : self.first + self.size + 2]
            ) != [*words, table.ids["."]]:
                raise ValueError("Invalid direct copy")
            return
        if 4 * self.run > 3 * self.size:
            raise ValueError("Long copied interval")
        stop = table.starts[table.row(self.second) + 1]
        for tail, _ in endings(table, self.second, stop):
            if tuple(words[-len(tail) :]) != tail:
                continue
            n = self.size - len(tail) + self.overlap
            if (
                3 <= n <= 6
                and n - self.overlap >= 2
                and len(tail) - self.overlap >= 2
                and list(table.text[self.first + 1 : self.first + 1 + n]) == words[:n]
            ):
                return
        raise ValueError("Missing overlap witness")


def audit(table: Index) -> None:
    """Recount all outcomes under the frozen rules, including abstentions."""
    ratings = scores("exchange")
    reports: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    prompts = [
        r.split("\t")[1].split() for r in PANEL.read_text(encoding="utf-8").splitlines()
    ]
    displays = dict(
        r.split("\t")
        for r in (DIR / "blind.tsv").read_text(encoding="utf-8").splitlines()
    )
    if ratings.keys() != displays.keys():
        raise ValueError("Mismatched ratings and proposals")
    for line in (DIR / "key.tsv").read_text(encoding="utf-8").splitlines():
        i, style, method, label, *numbers = line.split("\t")
        total = reports[(method, style)]
        total["cases"] += 1
        if label == "none":
            continue
        text = displays[label]
        prompt = prompts[int(i)]
        tokens = text.split()
        if key(text) != label or prompt != tokens[: len(prompt)] or tokens[-1] != ".":
            raise ValueError("Changed prompt, text or judgment key")
        words = table.encode(tokens[len(prompt) : -1])
        record = Record(*map(int, numbers))
        record.check(table, words, table.encode(prompt))
        close = near(table, words)
        total["answered"] += 1
        total["formed"] += ratings[label] >= 1
        total["coherent"] += ratings[label] == 2
        total["near"] += close
        total["near_and_coherent"] += close and ratings[label] == 2
    for (method, style), results in reports.items():
        print(method, style, dict(results))


if __name__ == "__main__":
    audit(Index(ROOT / "pg19" / "index"))
