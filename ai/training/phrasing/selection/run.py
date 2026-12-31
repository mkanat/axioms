"""Select a continuation from two sources of positional evidence."""

from __future__ import annotations

import argparse
import csv
from hashlib import sha256
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT
from ai.training.names.run import SOURCES
from ai.training.phrasing.data import OUT as PREVIOUS
from ai.training.phrasing.descriptions.gather import Study
from ai.training.phrasing.descriptions.run import record, starts
from ai.training.phrasing.evidence import Request
from ai.training.phrasing.ordering.run import Reader, best, panel
from ai.training.phrasing.ordering.search import focus

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.phrasing.descriptions.gather import Survey
    from ai.training.phrasing.ordering.positions import Pair
    from ai.training.phrasing.ordering.rank import Rank
    from ai.training.phrasing.ordering.run import Pool


OUT = PREVIOUS / "selection"


class Choice(NamedTuple):
    """One direction's best answers and the shared Mass for the first answer."""

    candidates: str = ""
    word: int = 0

    @property
    def answer(self) -> str:
        """Apply the same alphabetical decision as in the separate study."""
        return self.candidates.partition("|")[0]


class Signs(NamedTuple):
    """Observe two directions on one prompt, without the opposite question."""

    subject: str = ""
    positions: Pair = (0, 0)
    forward: int = 0
    reverse: int = 0
    ordered: Choice = Choice()
    reflected: Choice = Choice()

    @property
    def strong(self) -> bool:
        """Require repetition and at least a twofold directional advantage."""
        return self.forward >= 2 * max(1, self.reverse)

    @property
    def distinct(self) -> bool:
        """Require opposite signs to invoke different names and different Masses."""
        return bool(
            self.ordered.answer
            and self.reflected.answer
            and self.ordered.answer != self.reflected.answer
            and self.ordered.word != self.reflected.word
        )


def direction(pool: Pool, anchors: Pair) -> Choice:
    """Retain the first supporting observation in case of a tied score."""
    strengths: dict[str, Rank] = {}
    supporting = {}
    for candidate, readings in pool.rows:
        for observation in readings:
            if (observation.left.anchor, observation.right.anchor) != anchors:
                continue
            rank = observation.rank()
            title = candidate.title
            if rank > strengths.get(title, ()):
                strengths[title] = rank
                supporting[title] = observation.left.word
    answers = best(strengths)
    return Choice(answers, supporting.get(answers.partition("|")[0], 0))


def signed(reader: Reader, earlier: Survey) -> Signs:
    """Replay the signed procedure using the same initial subject article."""
    request = Request(earlier.prompt, earlier.title, earlier.row, (), [])
    source = focus(reader.book, request)
    # No candidate could pass the other shared-cue test in this case.
    if not source or not source.cues:
        return Signs(source.title if source else "")
    shift = reader.learn(source).actual
    a, b, direct, reverse = shift
    if not a or not b:
        return Signs(source.title)
    pool = reader.pool(source, (a, b))
    return Signs(
        source.title,
        (a, b),
        direct,
        reverse,
        direction(pool, (a, b)),
        direction(pool, (b, a)),
    )


def proposals(reader: Reader, study: Study, prompt: str) -> dict[str, str]:
    """Give every procedure the same isolated prompt."""
    words = reader.book.table.words
    earlier = study.question(prompt)
    ordinary = record(earlier, words)["described"]
    signs = signed(reader, earlier)
    choice = signs.ordered.candidates
    first = choice or ordinary
    active = signs.strong and signs.distinct
    return {
        "prompt": prompt,
        "subject": earlier.title,
        "signed_subject": signs.subject,
        "left": words[signs.positions[0]],
        "right": words[signs.positions[1]],
        "forward": str(signs.forward),
        "reverse": str(signs.reverse),
        "on": words[signs.ordered.word],
        "off": words[signs.reflected.word],
        "counterpart": signs.reflected.candidates,
        "active": str(int(active)),
        "described": ordinary,
        "ordered": choice,
        "available": first,
        "supported": first if signs.strong else ordinary,
        "distinct": first if signs.distinct else ordinary,
        "selected": first if active else ordinary,
        "opposite": signs.reflected.candidates if active else ordinary,
    }


def prompts() -> Iterator[str]:
    """Only the visible beginnings enter the decision."""
    yield from starts("previous")
    yield from starts("test")
    yield from panel("test")


def run(source: str) -> None:
    """Save one row per prompt before comparing any results."""
    reader = Reader(ROOT / source)
    study = Study(reader.book, reader.text)
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{source}.tsv"
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        for i, prompt in enumerate(prompts()):
            row = proposals(reader, study, prompt)
            if not i:
                writer.writerow(["i", *row])
            writer.writerow([i, *row.values()])
            if (i + 1) % 20 == 0:
                stream.flush()
                print(source, i + 1, flush=True)
    print(path, sha256(path.read_bytes()).hexdigest(), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", choices=SOURCES, default="structured")
    run(parser.parse_args().source)
