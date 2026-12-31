"""Recheck example sets from the original tokenized paragraphs and indexed links."""

from __future__ import annotations

import re
from collections import defaultdict
from dataclasses import dataclass, field
from itertools import islice
from typing import TYPE_CHECKING

from ai.training.corpus.links.lookup import Paragraphs, References

from .prepare import TASKS, WORK

if TYPE_CHECKING:
    from collections.abc import Sequence

SAMPLE = 12
DELETE = re.compile(r"[^a-z]")


def layer(page: int) -> int:
    """Independently reproduce the whole-article assignment."""
    x = page + 17
    for c in (0x7FEB352D, 0x846CA68B):
        shift = 16 if c == 0x7FEB352D else 15
        x = ((x ^ (x >> shift)) * c) % (1 << 32)
    slot = (x ^ (x >> 16)) % 100
    return 0 if not slot else 1 if slot < 10 else 2


def unspace(words: list[str]) -> tuple[str, set[int]]:
    """Take the endpoints of words on the projected line."""
    letters = []
    cuts = set()
    total = 0
    for word in words:
        w = DELETE.sub("", word)
        if w:
            total += len(w)
            cuts.add(total)
            letters.append(w)
    return "".join(letters), cuts


def flanks(text: Sequence[str] | str, i: int, j: int) -> tuple[str, ...]:
    """Inspect the two exterior flanks in the original case-folded text."""
    left = list(text[max(0, i - 4) : i])[::-1]
    right = list(text[j + 1 : j + 5])
    return *left, *([""] * (4 - len(left))), *right, *([""] * (4 - len(right)))


@dataclass
class Check:
    """Keep the distinct eight-column agreement masks by true outcome."""

    page: int
    gold: int
    words: tuple[str, ...]
    observations: set[tuple[int, int]] = field(default_factory=set)

    def add(self, text: Sequence[str] | str, i: int, j: int, value: int) -> None:
        """Compare columns on one aligned occurrence."""
        bits = sum(
            1 << k
            for k, (a, b) in enumerate(zip(self.words, flanks(text, i, j), strict=True))
            if a == b
        )
        self.observations.add((bits, value))

    def evaluate(self, k: int) -> list[int]:
        """Apply the quantifiers directly to the finite agreement masks."""

        def match(m: int) -> set[int]:
            return {y for x, y in self.observations if (x & m) == m}

        left = (1 << k) - 1
        pooled = match(0)
        for i in range(k):
            pooled &= match(1 << i) & match(16 << i)
        sides = match(left) & match(left << 4)
        joint = match(left * 17)
        prev = match((left >> 1) * 17)
        return [
            self.page,
            0,
            k,
            *(
                i
                for group in [pooled, sides, joint]
                for i in [len(group), int(self.gold in group)]
            ),
            len(pooled - prev),
            len(prev - pooled),
        ]


type Tests = dict[str, list[Check]]


def selected(task: str) -> Tests:
    """Use the first twelve query addresses, reconstructing text independently."""
    checks: Tests = defaultdict(list)
    with (
        (WORK / f"{task}.query").open(encoding="utf-8") as inp,
        Paragraphs("test") as doc,
        References("test") as answers,
    ):
        for line in islice(inp, SAMPLE):
            page, row, slot, *_, label = map(int, line.split())
            tokens = doc.text(row).casefold().split()
            if task == "mass":
                letters, cuts = unspace(tokens)
                pivot = letters[slot : slot + 2]
                exterior = flanks(letters, slot, slot + 1)
                y = 1 + int(slot + 1 in cuts)
            elif task == "mobility":
                y = 1 + int(slot >= len(tokens) - 1)
                start = slot if y == 1 else slot - len(tokens) + 1
                pivot = tokens[start] + " " + tokens[start + y]
                exterior = flanks(tokens, start, start + y)
            else:
                link = [r for r in answers.links(row) if r.stop == r.start + 1][slot]
                y = link.target
                pivot = tokens[link.start]
                exterior = flanks(tokens, link.start, link.start)
            if y != label:
                raise ValueError("Test outcome changed")
            checks[pivot].append(Check(page, y, exterior))
    return checks


def check_text(mass: Tests, movement: Tests, left: set[str], words: list[str]) -> None:
    """Scan for the original letters or word pairs at either distance."""
    letters, cuts = unspace(words)
    for key, checks in mass.items():
        p = letters.find(key)
        while p >= 0:
            for probe in checks:
                probe.add(letters, p, p + 1, 1 + int(p + 1 in cuts))
            p = letters.find(key, p + 1)
    for j, w in enumerate(words):
        if w in left:
            for d, v in enumerate(words[j + 1 : j + 3], start=1):
                for probe in movement.get(w + " " + v, []):
                    probe.add(words, j, j + d, d)


def inspect() -> dict[str, Tests]:
    """Skip the shared training token IDs, prefix indexes and compiled code."""
    mass = selected("mass")
    movement = selected("mobility")
    uses = selected("meaning")
    left = {key.split()[0] for key in movement}
    with Paragraphs("train") as pages, References("train") as links:
        for i in range(pages.page_count):
            if layer(i):
                continue
            info = pages.page(i)
            for r in range(info.first, info.stop):
                words = pages.text(r).casefold().split()
                check_text(mass, movement, left, words)
                for link in links.links(r):
                    if link.stop != link.start + 1:
                        continue
                    for probe in uses.get(words[link.start], []):
                        probe.add(words, link.start, link.start, link.target)
    return {"mass": mass, "mobility": movement, "meaning": uses}


def audit() -> None:
    """Check cardinalities, overlap and membership at every depth."""
    for task, groups in inspect().items():
        expected = sorted(
            probe.evaluate(k)
            for group in groups.values()
            for probe in group
            for k in range(5)
        )
        with (WORK / f"{task}.result").open(encoding="utf-8") as src:
            n = 3 if task == "meaning" else 2
            lines = [
                list(map(int, line.split())) for line in islice(src, SAMPLE * 5 * n)
            ]
            result = [x for x in lines if x[1] == 0]
        if result != expected:
            raise ValueError(f"Different {task} measurements")
        print(task, len(expected), sum(x[3] != 0 for x in expected))


if __name__ == "__main__":
    if set(TASKS) != {"mass", "mobility", "meaning"}:
        raise ValueError("Unexpected task")
    audit()
