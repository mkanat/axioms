"""Replay the pilot from paragraph rows and the two issued joint ledgers."""

from __future__ import annotations

import argparse
from itertools import zip_longest
from pathlib import Path
from struct import Struct
from typing import TYPE_CHECKING

from ai.training.prose.joint.alternatives.check.replay import (
    END,
    SILENCE,
    Cut,
    Paragraph,
    Training,
    Trial,
    View,
)

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

    from ai.training.prose.joint.alternatives.check.replay import Words


PROSE = Path("tmp/symbols/prose")
STUDY = PROSE / "joint" / "alternatives"
SOURCE = PROSE / "pilot" / "links"
JOINT = PROSE / "joint" / "pilot"
SCRATCH = STUDY / "check"
ISSUE = Struct("<7I")
RECORD = Struct("<21I")


def sentences(split: str, ids: dict[str, int]) -> Iterator[Words]:
    """Assign case-folded IDs as spellings first occur."""
    with (SOURCE / f"{split}.txt").open(encoding="utf-8") as stream:
        for line in stream:
            yield tuple(ids.setdefault(w, len(ids)) for w in line.casefold().split())


def load() -> tuple[Training, list[Paragraph], set[int]]:
    """Map article IDs independently of every stored positional index."""
    ids = {"": END}
    train = Training(sentences("train", ids))
    pages = {
        int(line.split("\t", 1)[0]): i
        for i, line in enumerate(
            (SOURCE / "dev.pages").read_text(encoding="utf-8").splitlines()
        )
    }
    records = (SOURCE / "dev.ids").read_text(encoding="ascii").splitlines()
    articles: list[Paragraph] = []
    number = 0
    for page, words in zip(records, sentences("dev", ids), strict=True):
        articles.append(Paragraph(pages[int(page)], number, words, train.clear(words)))
        number += len(words)
    return train, articles, {i for word, i in ids.items() if word.isalpha()}


def offered(horizon: int, rows: Sequence[Paragraph], train: Training) -> list[Trial]:
    """Check source order and derive the relevant literal decision at every assignment."""
    file = JOINT / ("dev.next" if horizon == 1 else "dev.six")
    previous = -1
    trials = []
    current = 0
    for number, *reply in ISSUE.iter_unpack(file.read_bytes()):
        if number <= previous:
            raise ValueError("Unordered or duplicate joint assignment")
        if END in reply and any(reply[reply.index(END) :]):
            raise ValueError("Nonempty words after End")
        if SILENCE in reply and len(set(reply)) != 1:
            raise ValueError("Incomplete mark of silence")
        while current + 1 < len(rows) and rows[current + 1].start <= number:
            current += 1
        paragraph = rows[current]
        cut = Cut(paragraph, number - paragraph.start + 1)
        if not 1 <= cut.used <= len(paragraph.words):
            raise IndexError(number)
        vote = train.vote(cut.context(five=False))
        trials.append(Trial(cut, vote, tuple(reply[:horizon])))
        previous = number
    return trials


def verify(expected: Path, candidate: Path) -> int:
    """Check every field in order, and reject missing or additional records."""
    matches = 0
    mine = RECORD.iter_unpack(expected.read_bytes())
    original = RECORD.iter_unpack(candidate.read_bytes())
    for new, prior in zip_longest(mine, original):
        if new != prior:
            raise ValueError((expected.name, matches, new, prior))
        matches += 1
    return matches


def build() -> None:
    """Keep the shared answers and C++ comparison closed during this pass."""
    train, rows, letters = load()
    print("paragraphs", len(rows), "clear", sum(p.clear for p in rows))
    SCRATCH.mkdir(exist_ok=True, parents=True)
    for horizon in (1, 6):
        ledger = offered(horizon, rows, train)
        for which in ("five", "whole"):
            totals = 0
            repeated = 0
            nearby = 0
            view = View(horizon, which == "five")
            name = f"{which}.{horizon}"
            with (SCRATCH / name).open("wb") as out:
                for values in view.evaluate(rows, ledger, letters):
                    out.write(RECORD.pack(*values))
                    totals += 1
                    repeated += values[3] > 0
                    nearby += values[9] > 0
            print(
                name,
                len(ledger),
                "assigned",
                totals,
                "scored",
                repeated,
                "repeated",
                nearby,
                "nearby",
            )


def compare() -> None:
    """Only the raw independent replay and the final comparison files are inputs."""
    for horizon in (1, 6):
        for which in ("five", "whole"):
            name = f"{which}.{horizon}"
            print(
                name, verify(SCRATCH / name, STUDY / "pilot" / name), "records matched"
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["build", "compare"])
    args = parser.parse_args()
    if args.action == "build":
        build()
    else:
        compare()
