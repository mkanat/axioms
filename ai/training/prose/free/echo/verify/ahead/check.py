"""Replay each decision from the offers, independently of the issuing loop."""

from __future__ import annotations

import json
from itertools import chain, starmap
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.free.echo.verify.ahead.issue import Choice
from ai.training.prose.free.echo.verify.ahead.write import TAGS
from ai.training.prose.free.metrics import Result
from ai.training.prose.free.sample import read
from ai.training.prose.free.score import check, load

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.free.echo.verify.offers import Rows, Words

type Raw = tuple[
    int, list[tuple[list[int], list[list[int]]]], dict[str, list[list[int]]]
]


def surplus(words: Words) -> int:
    """Subtract the number of distinct sixes from the number of real starts."""
    starts = range(len(words) - 5)
    return len(starts) - len({words[j : j + 6] for j in starts})


def real(x: Words) -> Words:
    """Discard a single explicit End."""
    return x[:-1] if x and not x[-1] else x


class Menu(NamedTuple):
    """Recorded alternatives and the generated text before the decision."""

    words: Words
    answers: Rows

    def forbidden(self) -> set[int]:
        """Detect an extra copy even when the old text already repeats."""
        before = surplus(self.words)
        return {
            i
            for i, x in enumerate(self.answers)
            if surplus(self.words + real(x)) > before
        }

    def complete(self) -> set[int]:
        """Retain the candidates with six real words."""
        return {i for i, x in enumerate(self.answers) if len(real(x)) == 6}

    def take(self, tag: str) -> int:
        """Check the ordinal of the first local choice."""
        if tag == "combined6":
            return 0
        if tag not in {"never", "strict"} and 0 in self.answers[0]:
            return 0
        return min(set(range(len(self.answers))) - self.forbidden(), default=0)

    def alert(self, tag: str) -> bool:
        """Apply the trigger to the menu *following* a tentative decision."""
        bad = self.forbidden()
        if tag == "length":
            return not self.complete()
        if tag == "repetition":
            return len(bad) == len(self.answers)
        return 0 in bad and not self.complete() - bad

    def available(self, tag: str) -> set[int]:
        """Give the full set of eligible next offers after an alternative."""
        if tag == "repetition":
            return {i for i, x in enumerate(self.answers) if x} - self.forbidden()
        return (
            self.complete()
            if tag in {"length", "same_trigger"}
            else self.complete() - self.forbidden()
        )


class Record(NamedTuple):
    """A complete opening record with the evidence and the published decisions."""

    n: int
    states: dict[Words, Rows]
    choices: dict[str, list[Choice]]

    def decision(self, tag: str, words: Words) -> Choice:
        """Require the earliest pair in lexicographic order among adequate proposals."""
        here = Menu(words, self.states[words])
        k = len(words)
        i = here.take(tag)
        ordinary = Choice(k, i, i, 0, -1)
        if tag in {"combined6", "hold", "never"} or k not in {6, 12, 18, 24}:
            return ordinary
        possible = here.complete() - here.forbidden()
        if i not in possible or surplus(words):
            return ordinary
        p = words + here.answers[i]
        if not Menu(p, self.states[p]).alert(tag):
            return ordinary
        for a in sorted(possible):
            if here.answers[a] == here.answers[i]:
                continue
            q = words + here.answers[a]
            accepted = Menu(q, self.states[q]).available(tag)
            if accepted:
                return Choice(k, i, a, 1, min(accepted))
        return Choice(k, i, i, 1, -1)

    def replay(self, tag: str) -> Result:
        """Verify proposals, the commitment unit and the stopping position."""
        words: Words = ()
        stop = "open"
        for event in self.choices[tag]:
            if stop != "open" or self.decision(tag, words) != event:
                raise ValueError((self.n, tag, event))
            response = self.states[words][event.chosen]
            if not response:
                stop = "abstain"
                continue
            if 0 in response:
                stop = "End"
            words += real(response)
            if tag == "commit" and event.switched:
                words += self.states[words][event.next_index]
            if len(words) == 36:
                stop = "limit"
        if stop == "open" or len(words) > 36:
            raise ValueError("Unfinished or excess decisions")
        return Result(words, stop)


def records(path: Path) -> Iterator[Record]:
    """Reject duplicate prefixes and malformed alternatives."""
    with path.open(encoding="ascii") as f:
        for line in f:
            item: Raw = json.loads(line)
            n, blocks, events = item
            states = {tuple(key): tuple(map(tuple, values)) for key, values in blocks}
            if len(states) != len(blocks) or set(events) != set(TAGS):
                raise ValueError("Duplicate prefix or different tags")
            if any(not v or (() in v and len(v) > 1) for v in states.values()):
                raise ValueError("Missing ballot or spurious abstention")
            for x in chain.from_iterable(states.values()):
                if 0 in x[:-1] or len(x) > 6 or (x and x[-1] and len(x) != 6):
                    raise ValueError("Malformed offer")
            yield Record(
                n,
                states,
                {tag: list(starmap(Choice, values)) for tag, values in events.items()},
            )


def verify(folder: Path) -> tuple[int, int]:
    """Compare every decision and every saved answer before scoring."""
    check(folder)
    starts = steps = 0
    streams = {tag: load(folder, tag) for tag in TAGS}
    for q, record in zip(
        read(folder / "openings.tsv"), records(folder / "trace.jsonl"), strict=True
    ):
        starts += 1
        if q.n != record.n:
            raise ValueError("Opening mismatch")
        for tag, answers in streams.items():
            if next(answers) != (q.n, record.replay(tag)):
                raise ValueError((q.n, tag, "Different reply"))
            steps += len(record.choices[tag])
    if any(next(it, None) is not None for it in streams.values()):
        raise ValueError("Extra continuation")
    return starts, steps
