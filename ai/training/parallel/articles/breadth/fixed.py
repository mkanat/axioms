"""Freeze a decision after position ten of every sufficiently long paragraph."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import Articles
from ai.training.parallel.articles.breadth.literal import CUT, DATA
from ai.training.parallel.articles.history.donor import donors
from ai.training.parallel.articles.history.select import Ballot, ballots, best, decide
from ai.training.parallel.articles.origins import (
    END,
    HISTORY,
    MAX_PREFIX,
    SUFFIX,
    Prompt,
    match,
)

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.parallel.align import Row

type Answers = dict[str, tuple[str, ...]]


class Bounds(NamedTuple):
    """Preserve the available six-position options before looking at a target."""

    all_rows: tuple[Row, ...]
    longest: tuple[Row, ...]
    copied: tuple[Row, ...]

    @classmethod
    def from_rows(cls, rows: tuple[Ballot, ...], width: int) -> Bounds:
        """Keep unique alternatives and those from rows tied on common suffix."""
        return cls(
            tuple(dict.fromkeys(x for row in rows for x in row.choices)),
            tuple(
                dict.fromkeys(
                    x for row in rows if row.source.suffix == width for x in row.choices
                )
            ),
            tuple(dict.fromkeys(row.source.copy for row in rows)),
        )


class Choice(NamedTuple):
    """Record the competing paragraphs and the proposal selected on visible text."""

    sources: tuple[int, ...]
    suffix: int
    support: int
    ordered: bool
    recurs: bool
    proposals: Answers
    options: Bounds

    def routes(self) -> Iterator[str]:
        """Expose the unconditional and stronger visible decision rules."""
        yield "triple"
        if self.ordered:
            yield "ordered"
        if self.recurs:
            yield "recurs"
        if self.suffix >= 6:
            yield "suffix6"
        if self.support >= 2:
            yield "votes2"


class Opening(NamedTuple):
    """Retain every denominator row, including those without a shared triple."""

    page: str
    row: int
    start: Row
    choice: Choice | None

    @classmethod
    def read(cls, line: str) -> Opening:
        """Restore one branch decision and its ten visible Masses."""
        page, row, start, c = json.loads(line)
        if len(start) != CUT:
            raise ValueError("Missing opening positions")
        if c is None:
            return cls(page, row, tuple(start), None)
        sources, suffix, support, ordered, recurs, answers, left = c
        item = Choice(
            tuple(sources),
            suffix,
            support,
            ordered,
            recurs,
            {k: tuple(v) for k, v in answers.items()},
            Bounds(*(tuple(tuple(x) for x in values) for values in left)),
        )
        return cls(page, row, tuple(start), item)


def choose(q: Prompt, prior: dict[int, Row], hits: list[tuple[int, int]]) -> Choice:
    """Choose among all original suffix matches regardless of subsequent screens."""
    subset = {i: prior[i] for i, _ in hits}
    candidates = donors(q, subset)
    if not candidates or len(candidates) != len(subset):
        raise ValueError("Incorrect candidate coverage")
    top, agreement = best(candidates)
    single = max(candidates, key=lambda c: c.suffix)
    rows = ballots(candidates)
    support = sum(agreement in r.choices for r in rows)
    # The winning proposal can come from a different paragraph than the strict cue.
    recurs = any(
        match(q.start, prior[i][:u], prior[i][u:], i) is not None for i, u in hits
    )
    # Ranking puts the longest matching fraction first. At ten positions any
    # fraction >= 1/2 already needs five ordered agreements.
    ordered = 2 * candidates[0].rank[0] >= 1 and len(candidates[0].positions) >= 5
    if recurs and not ordered:
        raise ValueError("An earlier recurrence failed its own overlap rule")
    transfer = decide(tuple(Ballot(c, (c.reuse,)) for c in candidates))[1]
    copies = decide(tuple(Ballot(c, (c.copy,)) for c in candidates))[1]
    answers = {
        "agreement": agreement,
        "single": single.reuse,
        "copy": single.copy,
        "transfer": transfer,
        "copies": copies,
    }
    return Choice(
        tuple(subset),
        top.suffix,
        support,
        ordered,
        recurs,
        answers,
        Bounds.from_rows(rows, top.suffix),
    )


def page_openings(page: str, first: int, rows: Iterator[Row]) -> Iterator[Opening]:
    """Index each paragraph for future use only after its own decision."""
    seen: dict[Row, list[tuple[int, int]]] = defaultdict(list)
    prior: dict[int, Row] = {}
    for r, row in enumerate(rows, first):
        if len(row) >= CUT:
            start = row[:CUT]
            hits = [
                (i, u) for i, u in seen.get(start[-SUFFIX:], ()) if i >= r - HISTORY
            ]
            q = Prompt(page, r, start, -1, (), ())
            yield Opening(page, r, start, choose(q, prior, hits) if hits else None)
        prior[r] = row
        prior.pop(r - HISTORY, None)
        for u in range(4, min(MAX_PREFIX, len(row)) + 1):
            seen[row[u - SUFFIX : u]].append((r, u))
        if END in row:
            raise ValueError("Boundary collision")


def records(split: str) -> Iterator[Opening]:
    """Traverse one page at a time with disjoint histories."""
    articles = Articles(split)
    for i in range(len(articles)):
        page = articles.at(i)
        rows = (tuple(line.split()) for line in articles.paragraphs(page))
        yield from page_openings(page.page, page.first, rows)


def saved(split: str) -> Iterator[Opening]:
    """Read frozen selections without opening article text or answer files."""
    previous = -1
    with (DATA / f"{split}.jsonl").open(encoding="utf-8") as f:
        for line in f:
            entry = Opening.read(line)
            if entry.row <= previous:
                raise ValueError("Duplicated or out of order opening")
            previous = entry.row
            yield entry


def write(split: str) -> None:
    """Save all openings and write the smaller list of literal requests."""
    DATA.mkdir(exist_ok=True, parents=True)
    totals = Counter()
    path = DATA / f"{split}.tsv"
    candidate = path.with_suffix(".pending")
    with (
        (DATA / f"{split}.jsonl").open("w", encoding="utf-8") as result,
        candidate.open("w", encoding="utf-8") as ask,
    ):
        for record in records(split):
            totals["cuts"] += 1
            result.write(
                json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n"
            )
            if record.choice:
                print(
                    record.page, record.row, " ".join(record.start), sep="\t", file=ask
                )
                totals.update(record.choice.routes())
            if totals["cuts"] % 100000 == 0:
                print(split, totals, flush=True)
    if path.exists() and candidate.read_bytes() != path.read_bytes():
        raise ValueError("Regenerated literal requests differ from the original run")
    candidate.replace(path)
    print(split, totals, flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--split", choices=["dev", "test"], default="dev")
    write(cli.parse_args().split)
