"""Count changed continuations and exact wording separately after one reset."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import astuple, dataclass, fields
from typing import TYPE_CHECKING, NamedTuple

from ai.training.editions.unpaired.write.resume.read import conditions
from ai.training.editions.unpaired.write.resume.run import arguments
from ai.training.editions.write.run import END, WIDE

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.editions.unpaired.write.resume.read import Example
    from ai.training.editions.unpaired.write.run import Job
    from ai.training.editions.write.run import Seq


class Attempt(NamedTuple):
    """Separate the prefix originally issued from the reference answer."""

    prefix: Seq
    rest: Seq


def methods(example: Example) -> Iterator[tuple[str, Attempt]]:
    """Only Given can start from words the original writer did not issue."""
    own = example.own
    yield "kept", Attempt(own.prefix, own.kept)
    yield "reset", Attempt(own.prefix, own.reset)
    yield "pinned", Attempt(own.prefix, own.pinned)
    yield "literal", Attempt(own.prefix, own.literal)
    yield "delay", Attempt(own.prefix, own.delay)
    yield "given", Attempt(example.question.row.y[:WIDE], example.given)


def groups(example: Example, prefixes: set[Seq]) -> Iterator[str]:
    """Keep an unconditional denominator and show selection on the initial words."""
    own = example.own
    q = example.question
    yield "eligible"
    if not own.prefix:
        return
    yield "written"
    if () not in prefixes:
        yield "common"
        if len(prefixes) == 1:
            yield "same_opening"
            if own.prefix == q.row.y[:WIDE]:
                yield "all_exact"
    if q.clear:
        yield "clear"
    if "k6_hard" in q.panels():
        yield "hard"
    if own.prefix == q.row.x[:WIDE]:
        yield "copied"
    else:
        yield "changed"
    correct = own.prefix == q.row.y[:WIDE]
    yield "matched" if correct else "missed"
    yield from origins(example, correct=correct)


def origins(example: Example, *, correct: bool) -> Iterator[str]:
    """Trace the actual first position contributing to the new ending."""
    o = example.own.origin
    if example.own.hide:
        yield "far"
        if correct:
            yield "far_matched"
        if example.own.kept != example.own.reset:
            yield "far_changed"
    if o.y == WIDE:
        yield "boundary"
        if correct:
            yield "boundary_matched"
        if o.reset_x < o.x:
            yield "before"
        elif o.reset_x > o.x:
            yield "after"
        else:
            yield "same_x"
    else:
        yield "inside"
        if correct:
            yield "inside_matched"
        moved = (o.x, o.y) != (o.reset_x, o.reset_y)
        yield "inside_shifted" if moved else "inside_still"


@dataclass
class Counts:
    """Count exact answers and paired changes from the uninterrupted writer."""

    n: int = 0
    ready: int = 0
    same: int = 0
    restored: int = 0
    disrupted: int = 0
    shorter: int = 0
    longer: int = 0
    six: int = 0
    six_gain: int = 0
    six_loss: int = 0
    end: int = 0
    end_gain: int = 0
    end_loss: int = 0
    whole: int = 0
    whole_gain: int = 0
    whole_loss: int = 0

    def add(self, example: Example, attempt: Attempt) -> None:
        """Use strict position seven onward, even when the first six missed."""
        own = example.own
        y = example.question.row.y
        target = (*y[WIDE:], END)
        answer = attempt.rest
        self.n += 1
        if own.prefix:
            self.ready += 1
            self.same += answer == own.kept
            self.restored += answer == own.kept and own.reset != own.kept
            self.disrupted += answer != own.kept and own.reset == own.kept
            self.shorter += len(answer) < len(own.kept)
            self.longer += len(answer) > len(own.kept)
        hit = answer[:WIDE] == target[:WIDE]
        old = own.kept[:WIDE] == target[:WIDE]
        self.six += hit
        self.six_gain += hit and not old
        self.six_loss += old and not hit
        hit = answer == target
        old = own.kept == target
        self.end += hit
        self.end_gain += hit and not old
        self.end_loss += old and not hit
        hit = hit and attempt.prefix == y[:WIDE]
        old = old and own.prefix == y[:WIDE]
        self.whole += hit
        self.whole_gain += hit and not old
        self.whole_loss += old and not hit


type Label = tuple[str, str, str, str]


def aggregate(job: Job) -> dict[Label, Counts]:
    """Produce per-book comparisons with matched eligibility across conditions."""
    group = conditions(job)
    table = defaultdict(Counts)
    for i in group[job.conditions[0]]:
        prefixes = {rows[i].own.prefix for rows in group.values()}
        for name, rows in group.items():
            example = rows[i]
            book = example.question.row.book
            panels = tuple(groups(example, prefixes))
            for method, attempt in methods(example):
                for panel in panels:
                    table[(book, name, panel, method)].add(example, attempt)
            if example.own.hide:
                own = example.own
                for method, text in (("hide", own.hide), ("neighbor", own.neighbor)):
                    for panel in (p for p in panels if p.startswith("far")):
                        table[(book, name, panel, method)].add(
                            example, Attempt(own.prefix, text)
                        )
    return dict(table)


def score(job: Job) -> None:
    """Write all nonempty cells. The main experiment includes zero cells as well."""
    rows = aggregate(job)
    with (job.out / "by_book.tsv").open("w", encoding="utf-8") as out:
        head = ("direction", "book", "condition", "panel", "method")
        print(*head, *(f.name for f in fields(Counts)), file=out, sep="\t")
        for label, counts in sorted(rows.items()):
            print(job.direction, *label, *astuple(counts), file=out, sep="\t")


if __name__ == "__main__":
    score(arguments(__doc__))
