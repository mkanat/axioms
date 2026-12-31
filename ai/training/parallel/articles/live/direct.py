"""Look up direct continuations of a new opening using the prepared article index."""

from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import Articles
from ai.training.parallel.articles import positions
from ai.training.parallel.articles.forecast import check, folded
from ai.training.parallel.articles.literal.run import INDICES
from ai.training.parallel.articles.origins import END, OUT
from ai.training.parallel.articles.propose import horizon

if TYPE_CHECKING:
    from collections.abc import Sequence

    from ai.training.parallel.align import Row

WORK = OUT / "live"
MAX_SUFFIX = 12


class Step(NamedTuple):
    """Keep the alignment width and raw next-Mass counts at every greedy step."""

    width: int
    support: int
    occurrences: int


class Answer(NamedTuple):
    """Six positions or End, with evidence at the initial and later alignments."""

    steps: tuple[Step, ...]
    support: int
    row: int
    cut: int
    whole: Row
    greedy: Row

    @classmethod
    def read(cls, line: str) -> Answer:
        """Require the same stopping conditions used by the separate batch reader."""
        if line == "0":
            return cls((), 0, -1, -1, (), ())
        trace, first, whole, greedy = line.split("\t")
        values = list(map(int, trace.split()))
        if not values or len(values) % 3:
            raise ValueError("Bad alignment record")
        steps = tuple(Step(*values[i : i + 3]) for i in range(0, len(values), 3))
        count, row, cut = map(int, first.split())
        a, b = tuple(whole.split()), tuple(greedy.split())
        check(a)
        check(b)
        if (
            len(steps) != len(b)
            or not 0 < count <= steps[0].occurrences
            or row < 0
            or cut < steps[0].width
        ):
            raise ValueError("Inconsistent whole continuation")
        if any(
            not 1 <= s.width <= MAX_SUFFIX or not 0 < s.support <= s.occurrences
            for s in steps
        ):
            raise ValueError("Inconsistent greedy evidence")
        return cls(steps, count, row, cut, a, b)

    @property
    def width(self) -> int:
        """Count the repeated positions used for the initial answer."""
        return self.steps[0].width if self.steps else 0

    def verify(self, start: Row, train: Articles) -> str | None:
        """Re-read the first original occurrence before displaying a continuation."""
        if not self.steps:
            return None
        p = train.by_row(self.row)
        terms = tuple(train.paragraphs(p)[self.row - p.first].casefold().split())
        if (
            terms[self.cut - self.width : self.cut] != folded(start[-self.width :])
            or horizon(terms[self.cut :]) != self.whole
        ):
            raise ValueError("Invalid direct support")
        return p.page


def indexed(
    openings: Sequence[Row], indices: Sequence[Path], *, block: int = 8192
) -> list[Answer]:
    """Query exact suffixes. The block size controls storage, never the evidence."""
    if not indices or block < 1:
        raise ValueError("Need training shards and a positive block size")
    for folder in indices:
        for filename in ("text", "starts", "counts", "positions", "words"):
            if not (folder / filename).is_file():
                raise FileNotFoundError(folder / filename)
    WORK.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=WORK) as d:
        root = Path(d)
        binary = root / "lookup"
        subprocess.run(
            [
                "g++",
                "-O3",
                "-std=c++20",
                "-Wall",
                "-Wextra",
                "-Werror",
                Path(__file__).with_name("lookup.cpp"),
                "-o",
                binary,
            ],
            check=True,
        )
        source = root / "questions"
        with source.open("w", encoding="utf-8") as f:
            for start in openings:
                tokens = folded(start[-MAX_SUFFIX:])
                if not tokens or END in tokens or any(x.split() != [x] for x in tokens):
                    raise ValueError("Only complete non-boundary symbols permitted")
                f.write("\t" + " ".join(tokens) + "\n")
        reply = subprocess.run(
            [binary, source, root, str(block), *indices],
            check=True,
            stdout=subprocess.PIPE,
            encoding="utf-8",
        )
        result = [Answer.read(line) for line in reply.stdout.splitlines()]
        if len(result) != len(openings):
            raise ValueError("Missing alignments")
        return result


def confirm(
    start: Row, old: Row, suffix: int, answer: Answer
) -> tuple[int, int] | None:
    """Count both proposals at the longer alignment when the direct methods agree."""
    if answer.width <= suffix or answer.whole != answer.greedy:
        return None
    align = start[-answer.width :]
    keys = [positions.query((), align + terms) for terms in (answer.whole, old)]
    with tempfile.TemporaryDirectory(dir=WORK) as d:
        source = Path(d)
        positions.count(source, keys)
        positions.verify(source, step=1)
        support = positions.read(source)
        return support[keys[0]], support[keys[1]]


def display(
    start: Row, old: Row = (), suffix: int = 0, revision: Row = ()
) -> dict[str, object]:
    """Show both direct controls and any triggered combinations."""
    item = indexed([start], INDICES)[0]
    page = item.verify(start, Articles("train"))
    result: dict[str, object] = {
        "whole12": " ".join(item.whole),
        "greedy12": " ".join(item.greedy),
        "direct_evidence": {
            "training_article": page,
            "training_row": item.row if page else None,
            "cut": item.cut if page else None,
            "whole_support": item.support,
            "greedy_steps": [s._asdict() for s in item.steps],
        },
    }
    if old:
        counts = confirm(start, old, suffix, item)
        switch = counts == (2, 0)
        result.update(
            {
                "earlier_suffix": suffix,
                "direct_and_prior_page_counts_up_to_two": counts,
                "confirmed": " ".join(item.whole if switch else old),
            }
        )
        if revision:
            result["together"] = " ".join(item.whole if switch else revision)
    return result
