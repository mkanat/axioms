"""Find every training vote for each selected return of the opening Collection."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import mapped
from ai.training.recurrence.ledger import DATA, SOURCE, load, numbers, trials
from ai.training.recurrence.survey import DIRECTORY

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.recurrence.ledger import Seq, Trial

WORK = DIRECTORY / "structure"
METHODS = {
    "move": ("literal", "after", "end_whole"),
    "step": ("column", "after_step", "end_column"),
}


class Pattern(NamedTuple):
    """Represent X A X E, recording how much of the return fits on the page."""

    x: Seq
    middle: Seq
    tail: Seq
    shown: int

    @classmethod
    def make(cls, trial: Trial, method: str) -> Pattern:
        """Use the writer's recorded offset, even when other Xs are present."""
        w = int(trial.data["w"])
        h = trial.vote(method).step
        if h >= 6 or not 1 <= w <= 5:
            raise ValueError("Expected the return of an opening Collection")
        x = trial.visible[:w]
        answer = trial.replies[method]
        shown = min(w, 6 - h)
        if answer[h : h + w] != x[:shown]:
            raise ValueError("The recorded X does not match the proposal")
        return cls(x, trial.visible[w:] + answer[:h], answer[h + w :], shown)

    def line(self) -> str:
        """Serialize the small query file without access to reference answers."""
        return "\t".join(
            str(v)
            for v in (
                self.shown,
                len(self.x),
                len(self.middle),
                *self.x,
                *self.middle,
                *self.tail,
            )
        )

    @classmethod
    def parse(cls, line: str) -> Pattern:
        """Decode the token IDs for the query."""
        shown, w, n, *data = numbers(line)
        return cls(tuple(data[:w]), tuple(data[w : w + n]), tuple(data[w + n :]), shown)


def span(a: Seq, b: Seq) -> int:
    """Return the minimum width of one changed interval with both ends aligned.

    The two lengths may differ. Maximize the sum of the two common flanks up to
    the length of the shorter sequence. If they overlap, either can be reduced
    to preserve any two required nonoverlapping anchors already checked.
    """
    bound = min(len(a), len(b))
    left = 0
    while left < bound and a[left] == b[left]:
        left += 1
    right = 0
    while left + right < bound and a[-1 - right] == b[-1 - right]:
        right += 1
    return max(len(a), len(b)) - left - right


class Support(NamedTuple):
    """Retain the nearest donor and the variation among all supporting rows."""

    nearest: int
    width: int
    sites: int
    pages: int
    same_length: int
    same_x: int
    equal_width: int
    distinct_x: int


class Sites:
    """Group only complete training returns, then match both flanks and reply."""

    def __init__(self) -> None:
        """Map the training text and the eligible occurrences from the first pass."""
        self.raw = memoryview(mapped(DATA / "sites")).cast("I")
        self.text = memoryview(mapped(SOURCE / "index" / "text")).cast("I")
        self.starts = memoryview(mapped(SOURCE / "index" / "starts")).cast("I")
        with (DATA / "frames").open(encoding="utf-8") as f:
            self.frames = [numbers(line)[-3:] for line in f]
        self.by_step: dict[int, list[list[int]]] = {}

    def group(self, frame: int, h: int) -> list[int]:
        """Find candidates with the required offset of the first return."""
        if frame not in self.by_step:
            bins: list[list[int]] = [[] for _ in range(6)]
            start, n, expected = self.frames[frame]
            for i in range(start, start + n):
                at = self.raw[4 * i + 3]
                if at < 6:
                    bins[at].append(i)
            if sum(map(len, bins)) != expected:
                raise ValueError("Inconsistent count of positive training examples")
            self.by_step[frame] = bins
        return self.by_step[frame][h]

    def voters(
        self, trial: Trial, method: str, query: Pattern
    ) -> Iterator[tuple[int, int, Seq, Seq]]:
        """Match both fixed flanks and the entire voted proposal."""
        h = trial.vote(method).step
        b, c = int(trial.data["b"]), int(trial.data["c"])
        opening = trial.visible[len(query.x) :]
        lead = trial.replies[method][:h]
        for i in self.group(int(trial.data["frame"]), h):
            page, q, w, _ = self.raw[4 * i : 4 * i + 4]
            if q - w < b + c:
                continue
            start = self.starts[page]
            cut = start + q
            stop = cut + h + w
            if (
                tuple(self.text[start + w : start + w + b]) != opening[:b]
                or tuple(self.text[cut - c : cut]) != opening[-c:]
                or tuple(self.text[cut : cut + h]) != lead
                or tuple(self.text[stop : stop + len(query.tail)]) != query.tail
            ):
                continue
            y = tuple(self.text[start : start + w])
            if tuple(self.text[cut + h : stop]) != y:
                raise ValueError("Not a repeat")
            yield i, page, y, tuple(self.text[start + w : cut])

    def support(self, trial: Trial, method: str, query: Pattern) -> Support:
        """Rebuild the winning voter subset without using the held-out words."""
        vote = trial.vote(method)
        records = list(self.voters(trial, method, query))
        if len(records) != vote.count or records[0][0] != vote.first:
            raise ValueError("Disagreement on the number or order of votes")
        opening = trial.visible[len(query.x) :]
        gap, first = min((span(opening, middle), i) for i, _, _, middle in records)
        return Support(
            first,
            gap,
            len(records),
            len({page for _, page, _, _ in records}),
            sum(len(middle) == len(opening) for *_, middle in records),
            sum(y == query.x for _, _, y, _ in records),
            sum(len(y) == len(query.x) for _, _, y, _ in records),
            len({y for _, _, y, _ in records}),
        )


def answers(trial: Trial, method: str) -> Iterator[int]:
    """Mark exact replies using the reference, including a possible early End."""
    for other in (method, *METHODS[method], "end_refresh"):
        yield int(trial.replies[other] == trial.answer)


def run(split: str) -> None:
    """Write a record for each Move or Step answer that calls for X."""
    WORK.mkdir(exist_ok=True, parents=True)
    v = load(split)
    sites = Sites()
    queries: dict[Pattern, int] = {}
    count = 0
    with (WORK / f"{split}.cases").open("w", encoding="utf-8") as f:
        print(
            "row",
            "cut",
            "method",
            "number",
            "step",
            "w",
            "b",
            "c",
            "frame",
            "clear",
            "vote_tie",
            "first",
            "six",
            "output_six",
            "correct",
            "direct",
            "after",
            "suffix",
            "refresh",
            *Support._fields,
            sep="\t",
            file=f,
        )
        for t in trials(split, v):
            for method in METHODS:
                vote = t.vote(method)
                if vote.step == 6:
                    continue
                query = Pattern.make(t, method)
                key = queries.setdefault(query, len(queries))
                support = sites.support(t, method, query)
                out = t.replies[method]
                print(
                    t.row,
                    t.cut,
                    method,
                    key,
                    vote.step,
                    len(query.x),
                    t.data["b"],
                    t.data["c"],
                    t.data["frame"],
                    int(t.clear),
                    vote.tied,
                    vote.first,
                    int(len(t.answer) == 6 and 0 not in t.answer),
                    int(len(out) == 6 and 0 not in out),
                    *answers(t, method),
                    *support,
                    sep="\t",
                    file=f,
                )
                count += 1
    with (WORK / f"{split}.patterns").open("w", encoding="utf-8") as f:
        for pattern in queries:
            print(pattern.line(), file=f)
    print(count, "proposals using", len(queries), "distinct queries")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    run(parser.parse_args().split)
