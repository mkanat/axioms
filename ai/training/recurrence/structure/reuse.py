"""Count whole passages for the paired Exact first controls after testing."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import Index
from ai.training.corpus.articles.index import shards
from ai.training.corpus.articles.lookup import Articles
from ai.training.recurrence.ledger import load, numbers, records, trials
from ai.training.recurrence.policy import prefer
from ai.training.recurrence.structure.absence import scan
from ai.training.recurrence.structure.audit import Place
from ai.training.recurrence.structure.collect import WORK, Pattern, Sites
from ai.training.recurrence.structure.search import run_part

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.recurrence.ledger import Record, Seq, Trial
    from ai.training.recurrence.structure.search import Marks


class Result(NamedTuple):
    """A six-real-token opportunity where the paired writer proposed a return."""

    row: int
    method: str
    pattern: Pattern
    group: str
    tied: bool
    votes: int
    scores: tuple[int, ...]

    def kinds(self, *, found: bool) -> Iterator[str]:
        """Partition the same six-token proposals by source of evidence."""
        yield "all"
        yield self.group
        if self.group == "elsewhere":
            yield "elsewhere-match" if found else "elsewhere-miss"
        yield "whole" if found else "absent"
        if self.pattern.shown < len(self.pattern.x):
            yield "partial"
            return
        yield "complete"
        yield "complete-whole" if found else "complete-absent"
        if not found and self.votes >= 2:
            yield "complete-absent-two"
        if not found and not self.tied:
            yield "complete-absent-untied"


def donor(pool: Sites, t: Trial, method: str, item: Pattern) -> bool:
    """Verify Y, both flanks of the reply and whether the donor supplies P."""
    vote = t.vote(method)
    j = 4 * vote.first
    r, q, a, h = pool.raw[j : j + 4]
    start = pool.starts[r]
    words = pool.text[start : pool.starts[r + 1]]
    if h != vote.step or tuple(words[:a]) != tuple(words[q + h : q + h + a]):
        raise ValueError("Inconsistent source")
    k = q + h + a
    p = t.visible[len(item.x) :]
    if (
        tuple(words[q : q + h]) != item.middle[len(p) :]
        or tuple(words[k : k + len(item.tail)]) != item.tail
    ):
        raise ValueError("Inconsistent literal words")
    return tuple(words[a:q]) == p


def outcomes(t: Trial, original: Trial, method: str) -> tuple[int, ...]:
    """Check only answers on the same eligible cut."""
    names = (
        (method, "literal", "after")
        if method == "move"
        else (method, "column", "after_step")
    )
    a = original.replies
    suffix = a["end_whole"]
    prior = prefer(original.vote("move"), a["move"], suffix)
    proposals = [*(t.replies[k] for k in names), suffix, prior]
    return tuple(int(words == t.answer) for words in proposals)


def propose(pool: Sites, t: Trial, d: Record, position: str) -> Iterator[Result]:
    """Classify most passages directly from verified positions of P."""
    if (t.row, t.cut) != (int(d["row"]), int(d["cut"])):
        raise ValueError("Inconsistent trial")
    if 0 in t.answer:
        return
    trial = t._replace(
        data=d,
        replies={
            k: numbers(d[k])
            for k in ("move", "step", "literal", "column", "after", "after_step")
        },
    )
    missing = numbers(position)[0] < 0
    for m in ("move", "step"):
        vote = trial.vote(m)
        if vote.step == 6:
            continue
        item = Pattern.make(trial, m)
        direct = donor(pool, trial, m, item)
        if direct != (d["exact"] == "1") or (direct and missing):
            raise ValueError("Inconsistent direct source")
        group = "direct" if direct else "absent-P" if missing else "elsewhere"
        yield Result(
            t.row, m, item, group, bool(vote.tied), vote.count, outcomes(trial, t, m)
        )


def collect(split: str) -> list[Result]:
    """Restore the recorded decisions and count the size of the retained groups."""
    v = load(split)
    pool = Sites()
    full = records(WORK / f"{split}.exact.tsv")
    totals: Counter[str] = Counter()
    cases = []
    with (WORK / f"{split}.replay").open(encoding="utf-8") as f:
        for t, d, position in zip(trials(split, v), full, f, strict=True):
            totals["openings"] += 1
            totals["one-site"] += d["sites"] == "1"
            totals["without-repeat"] += d["repeats"] == "0"
            totals["move-tied"] += numbers(d["move_vote"])[1]
            cases.extend(propose(pool, t, d, position))
    for key, value in totals.items():
        print(key, value)
    return cases


def other_matches(split: str, cases: list[Result]) -> set[Pattern]:
    """Search residual cases anywhere, then independently cross-check both outcomes."""
    queries: dict[Pattern, Marks] = {
        z.pattern: {} for z in cases if z.group == "elsewhere"
    }
    training = Articles("train")
    words = load(split).words
    print("Additional whole-passage queries", len(queries), flush=True)
    for part in shards():
        run_part(
            Index(part.directory), part.first, training.rows, words, queries.items()
        )
    found = set()
    pending: dict[Seq, set[Seq]] = defaultdict(set)
    for item, locations in queries.items():
        if "whole" not in locations:
            pending[item.middle].add(item.tail)
            continue
        at = locations["whole"]
        page = training.by_row(at.paragraph)
        row = [
            *training.paragraphs(page)[at.paragraph - page.first].casefold().split(),
            "",
        ]
        Place(at, "whole", item).check(row, words, page.first)
        found.add(item)
    if pending:
        scan(split, pending)
    print("Additional whole-passage matches", len(found))
    return found


@dataclass
class Totals:
    """Keep counts, including alternative recoveries on the same openings."""

    n: int = 0
    pages: set[int] = field(default_factory=set)
    hits: set[int] = field(default_factory=set)
    score: list[int] = field(default_factory=lambda: [0] * 5)

    def add(self, c: Result) -> None:
        """Score a single cut once in each applicable set."""
        self.n += 1
        self.pages.add(c.row)
        if c.scores[0]:
            self.hits.add(c.row)
        for i, value in enumerate(c.scores):
            self.score[i] += value


def run(split: str) -> None:
    """Tabulate the post-test analysis with the frozen proposals unchanged."""
    cases = collect(split)
    found = other_matches(split, cases)
    groups: dict[tuple[str, str], Totals] = defaultdict(Totals)
    for c in cases:
        for group in c.kinds(found=c.group == "direct" or c.pattern in found):
            groups[(c.method, group)].add(c)
    print(
        "method group cuts pages hit_pages hits direct_literal insert_after suffix original_prefer"
    )
    for key, totals in sorted(groups.items()):
        print(*key, totals.n, len(totals.pages), len(totals.hits), *totals.score)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    run(parser.parse_args().split)
