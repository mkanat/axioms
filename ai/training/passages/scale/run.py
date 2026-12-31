"""Score fixed trials against nested training sources and visible paragraphs."""

from __future__ import annotations

import argparse
import mmap
import struct
from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from itertools import groupby
from typing import TYPE_CHECKING

from ai.training.completion.index import Index
from ai.training.corpus.prepare import ROOT
from ai.training.passages.run import Match, prefer, rows, winners
from ai.training.passages.scale.history import Histories
from ai.training.passages.scale.prepare import (
    END,
    WORK,
    paragraphs,
    requests_for,
    sizes,
)

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.passages.run import Choices, Frame
    from ai.training.passages.scale.history import Visible
    from ai.training.passages.scale.prepare import Request, Row, Scale

METHODS = (
    "train",
    "recurring",
    "joint",
    "document",
    "agreement",
    "shuffled",
    "unrelated",
)


def mapped(path: Path) -> memoryview[int]:
    """Map the native unsigned integer tables produced by the collector."""
    with path.open("rb") as file:
        if path.stat().st_size == 0:
            return memoryview(b"").cast("I")
        return memoryview(mmap.mmap(file.fileno(), 0, access=mmap.ACCESS_READ)).cast(
            "I"
        )


@dataclass(frozen=True)
class Profile:
    """Keep the winners once, including for large shared training sets."""

    match: Match
    best: set[str]

    def narrow(self, eligible: Counter[str]) -> Choices:
        """Recover the original restriction by walking the smaller support."""
        counts = self.match.counts
        if shared := self.best & eligible.keys():
            return shared
        small, other = (
            (eligible, counts) if len(eligible) < len(counts) else (counts, eligible)
        )
        return winners(Counter({w: counts[w] for w in small if w in other}))


class Training:
    """Read exact static matches by cutoff and visible origins."""

    def __init__(
        self,
        work: Path,
        index: Index,
        steps: list[Scale],
        requests: dict[Request, int],
    ) -> None:
        """Verify that request IDs and corpus boundaries match this evaluation."""
        self.words = index.words.copy()
        self.words[0] = END
        self.ids = index.ids
        self.alpha = (work / "alpha").read_bytes()
        self.frequency_table = mapped(work / "frequency")
        if len(self.frequency_table) != len(steps) * len(self.words):
            raise ValueError("Incomplete training counts")
        self.data = mapped(work / "data")
        self.requests = requests
        with (work / "requests").open(encoding="utf-8") as f:
            if list(map(int, next(f).split())) != [len(steps), len(requests)] or list(
                map(int, next(f).split())
            ) != [s.stop for s in steps]:
                raise ValueError("Wrong training sources")
            for request, line in zip(requests, f, strict=True):
                any_mass, query = request
                if list(map(int, line.split())) != [
                    int(any_mass),
                    *(self.ids.get(w, 0) for w in query),
                ]:
                    raise ValueError("Wrong evaluation prompts")
        self.lookup: list[dict[int, tuple[int, ...]]] = [{} for _ in steps]
        with (work / "keys").open(encoding="utf-8") as keys:
            for line in keys:
                step, number, *entry = map(int, line.split())
                if number in self.lookup[step] or len(entry) < 3:
                    raise ValueError("Invalid training match")
                self.lookup[step][number] = tuple(entry)
        self.decode = lru_cache(maxsize=128)(self._read)

    def frequency(self, step: int, answer: str) -> int:
        """Look up the answer only after deciding on the candidates."""
        code = 0 if answer == END else self.ids.get(answer)
        if code is None:
            return 0
        return self.frequency_table[step * len(self.words) + code]

    def _read(self, entry: tuple[int, ...], *, any_mass: bool) -> Profile:
        if not entry:
            return Profile(Match(), set())
        matched, adjacent, *offsets = entry
        result = Match((matched, adjacent))
        for offset in offsets:
            p = offset // 4
            n = self.data[p]
            pairs = self.data[p + 1 : p + 1 + 2 * n]
            if len(pairs) != 2 * n:
                raise ValueError("Truncated candidate counts")
            counts: dict[str, int] = {
                self.words[w]: count
                for w, count in struct.iter_unpack("II", pairs)
                if any_mass or self.alpha[w]
            }
            result.counts.update(counts)
        if not result.counts:
            raise ValueError("Empty match with positive strength")
        return Profile(result, winners(result.counts))

    def profile(self, step: int, request: Request) -> Profile:
        """Add the disjoint strongest projections for one query."""
        return self.decode(
            self.lookup[step].get(self.requests[request], ()), any_mass=request[0]
        )


@dataclass(frozen=True)
class Local:
    """A local alignment can be used against all training sizes."""

    full: Match
    best: set[str]
    nested: set[str]
    seen: Counter[str]

    @classmethod
    def at(cls, data: Visible, query: Frame, i: int) -> Local:
        """Compute full and recent preferences before consulting training."""
        full, recent = data.align(query, i)
        return cls(full, winners(full.counts), prefer(recent, full), data.seen)

    def agreement(self, train: Profile) -> Choices:
        """Apply the same rule to both controls."""
        if shared := train.narrow(self.full.counts):
            return shared
        if self.full.strength >= train.match.strength:
            return self.nested
        return train.narrow(self.seen) or train.best


def predict(
    train: Profile, document: Local, shuffled: Local, unrelated: Local
) -> tuple[str, tuple[Choices, ...]]:
    """Reuse common steps of the passage rules. No answer enters here."""
    recurring = train.narrow(document.seen) or train.best
    shared = train.narrow(document.full.counts)
    stronger = document.full.strength >= train.match.strength
    if shared:
        route, agreement = "shared", shared
    elif stronger:
        route, agreement = "local", document.nested
    else:
        route, agreement = "fallback", recurring
    return route, (
        train.best,
        recurring,
        shared or recurring,
        document.best if stronger else train.best,
        agreement,
        shuffled.agreement(train),
        unrelated.agreement(train),
    )


def answer_for(row: Row, *, any_mass: bool) -> str:
    """Read the held-out Mass at the chosen position, including paragraph end."""
    i = row.cut if any_mass else row.blank
    if i is None:
        raise ValueError("No answer for an ineligible row")
    return END if i == len(row.words) else row.words[i]


def trials(
    training: Training, steps: list[Scale], root: Path, split: str
) -> Iterator[tuple[str | int, ...]]:
    """Score before revealing any new positions to the local histories."""
    decoy = rows(root, "train")
    for doc, group in groupby(paragraphs(root, split), key=lambda row: row.doc):
        block = list(group)
        histories = [Histories(block, any_mass=flag) for flag in (False, True)]
        for row in block:
            for task, request in row.requests():
                any_mass, query = request
                history = histories[int(any_mass)]
                local = Local.at(history.document, query, row.i)
                mixed = Local.at(history.shuffled, query, row.i)
                other = Local.at(history.unrelated, query, row.i)
                for step, size in enumerate(steps):
                    train = training.profile(step, request)
                    route, predictions = predict(train, local, mixed, other)
                    answer = answer_for(row, any_mass=any_mass)
                    slot, repeated = history.document.triples(query, answer)
                    yield (
                        task,
                        size.tokens,
                        doc,
                        row.i,
                        "end"
                        if answer == END
                        else "alpha"
                        if answer.isalpha()
                        else "other",
                        training.frequency(step, answer),
                        local.seen[answer],
                        int(slot),
                        int(repeated),
                        int(answer in train.match.counts),
                        int(answer in local.full.counts),
                        *train.match.strength,
                        *local.full.strength,
                        route,
                        *(len(p) if answer in p else -len(p) for p in predictions),
                    )
            decoy_row = next(decoy)
            for history in histories:
                history.advance(row, decoy_row)
        print(f"{doc} complete", flush=True)


def evaluate(root: Path, split: str) -> None:
    """Save the signed number of tied winners per method. Zero means abstain."""
    work = WORK / root.name / split
    index = Index(root / "index")
    steps = sizes(root, index)
    training = Training(work, index, steps, requests_for(root, split))
    with (work / "scores.tsv").open("w", encoding="utf-8") as output:
        print(
            "task",
            "tokens",
            "doc",
            "row",
            "kind",
            "frequency",
            "seen",
            "slot",
            "repeated",
            "offered",
            "visible_offer",
            "training",
            "adjacent",
            "local",
            "near",
            "route",
            *METHODS,
            sep="\t",
            file=output,
        )
        for trial in trials(training, steps, root, split):
            print(*trial, sep="\t", file=output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", choices=["wiki", "pg19"])
    parser.add_argument("split", choices=["dev", "test"])
    args = parser.parse_args()
    evaluate(ROOT / args.corpus, args.split)
