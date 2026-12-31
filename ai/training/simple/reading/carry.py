"""Prepare unlabeled writer prompts and check which values the replies follow."""

from __future__ import annotations

import argparse
import csv
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.reading import number
from ai.training.simple.reading.corpus import (
    DATA,
    METHODS,
    SPLITS,
    Reply,
    display,
    rank,
)
from ai.training.simple.reading.record import digest, report, save, tsv

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

    from ai.training.simple.reading.corpus import Key
    from ai.training.simple.reading.number import Exchange

OUT = DATA / "carry"
type Replies = dict[str, Reply]
type Contrast = tuple[Reply, Reply, Reply]


class Prompt(NamedTuple):
    """Hide the values to judge, answer location, target length and change type."""

    case: Exchange
    early: int
    variant: str

    @property
    def cut(self) -> int:
        """Number of actual Simple positions available to the writer."""
        return self.case.site.pivot - self.early

    def issue(self) -> str:
        """Supply just the ordinary introduction and the visible Simple prefix."""
        a = display(self.case.change(self.variant))
        b = display(self.case.simple[: self.cut])
        return f"{a}\t{b}\n"

    def order(self) -> str:
        """Mix changed and unchanged sources in a stable order unrelated to answers."""
        return rank("carry", self.case.who.code(), self.early, self.variant)


def prepare(cases: list[Exchange]) -> list[Prompt]:
    """Use every admissible article for the intervention and its two controls."""
    return sorted(
        (
            Prompt(q, early, change)
            for q in cases
            for early in (0, 3)
            if q.site.pivot >= early
            for change in number.CONDITIONS
        ),
        key=Prompt.order,
    )


def decode(questions: list[Prompt], path: Path) -> list[Replies]:
    """Require complete replies even when a method passes."""
    out: list[Replies] = [{} for _ in questions]
    with path.open(encoding="utf-8") as stream:
        for line in csv.DictReader(stream, delimiter="\t", quoting=csv.QUOTE_NONE):
            method = line["method"]
            if method not in METHODS:
                continue
            p = int(line["page"])
            if not 0 <= p < len(questions) or int(line["cut"]) != questions[p].cut:
                raise ValueError(("Wrong prompt or cut", line))
            if method in out[p]:
                raise ValueError(("Repeated writing method", p, method))
            out[p][method] = Reply.decode(line["words"], line["stop"])
    if not all(group.keys() == set(METHODS) for group in out):
        raise ValueError("Missing writer output")
    return out


class Outcome(NamedTuple):
    """Compare a direct reply to what happens after the ordinary sources change."""

    case: Exchange
    early: int
    method: str
    attempts: Contrast

    def printed(self, n: int) -> str:
        """Observe one offered word, if any, at the intended location."""
        tokens = self.attempts[n].text
        return tokens[self.early] if len(tokens) > self.early else ""

    def writes(self, n: int, value: str) -> bool:
        """Check the entire unsupplied segment through that position."""
        stop = self.case.site.pivot
        prior = self.case.simple[stop - self.early : stop]
        expected = (*prior, value)
        return self.attempts[n].text[: self.early + 1] == expected

    def follows(self) -> bool:
        """Require the exact initial continuation through the intended value twice."""
        return self.writes(0, self.case.x) and self.writes(1, self.case.y)

    def flags(self) -> tuple[bool, ...]:
        """Keep exact comparisons, switches with wrong prefixes and omissions apart."""
        x, y = self.case.x, self.case.y
        a, b, c = (self.printed(i) for i in range(3))
        both = self.follows()
        return (
            self.attempts[0].stop == "pass",
            not a,
            not b,
            a == x,
            b == y,
            a == x and b == y,
            a == y and b == x,
            a == x and b == x,
            a == y and b == y,
            self.writes(0, x),
            self.writes(1, y),
            both,
            c == x,
            c == y,
            c == number.MASK,
            c not in {x, y} and both,
            self.attempts[0] == self.attempts[1],
        )


COUNTS = (
    "pass no_word no_word_after x_after_original y_after_exchange "
    "both_positions opposite_positions both_x both_y "
    "exact_original exact_exchange exact_both "
    "x_after_withholding y_after_withholding square exact_both_no_recall identical"
)


def match(questions: list[Prompt], replies: list[Replies]) -> list[Outcome]:
    """Regroup anonymous prompts and verify the source-free control."""
    readings: dict[tuple[Exchange, int, str], dict[str, Reply]] = {}
    for question, words in zip(questions, replies, strict=True):
        for method, reply in words.items():
            key = (question.case, question.early, method)
            target = readings.setdefault(key, {})
            if question.variant in target:
                raise ValueError(("Repeated source", question))
            target[question.variant] = reply
    out = []
    for (case, early, name), results in readings.items():
        a, b, c = (results[v] for v in number.CONDITIONS)
        if name == "target" and not a == b == c:
            raise ValueError("Source-free writing changed after a source edit")
        out.append(Outcome(case, early, name, (a, b, c)))
    return out


def unseen_run(q: Exchange, width: int) -> bool:
    """Exclude direct copying of a contiguous run through the marked value."""
    p, i = q.site.pivot, q.site.original
    return p >= width and (
        i < width or q.simple[p - width : p] != q.source[i - width : i]
    )


def memberships(
    cases: list[Exchange], balanced_cases: list[Exchange]
) -> dict[str, set[Key]]:
    """Keep the designed balanced sample separate from the natural frequencies."""
    sets: dict[str, set[Key]] = {
        "all": {q.who for q in cases},
        "balanced": {q.who for q in balanced_cases},
    }
    for q in cases:
        first, smaller = number.cell(q)
        sets.setdefault("earlier" if first else "later", set()).add(q.who)
        sets.setdefault("smaller" if smaller else "larger", set()).add(q.who)
        sets.setdefault(q.strength, set()).add(q.who)
        for width in (1, 3):
            if unseen_run(q, width):
                sets.setdefault(f"new_{width + 1}", set()).add(q.who)
    return sets


def summary(
    sets: dict[str, set[Key]], outcomes: list[Outcome]
) -> Iterator[Iterable[object]]:
    """Give one vote to each eligible article at each cut."""
    for early in (0, 3):
        for group, who in sets.items():
            for name in METHODS:
                sample = [
                    q.flags()
                    for q in outcomes
                    if q.case.who in who and q.method == name and q.early == early
                ]
                if sample:
                    yield (
                        early,
                        group,
                        name,
                        len(sample),
                        *(sum(row) for row in zip(*sample, strict=True)),
                    )


def compare(
    sets: dict[str, set[Key]], outcomes: list[Outcome]
) -> Iterator[Iterable[object]]:
    """Compare the strict intervention success on the same articles."""
    for early in (0, 3):
        for group, who in sets.items():
            lists = {
                name: {
                    q.case.who: q
                    for q in outcomes
                    if q.case.who in who and q.method == name and q.early == early
                }
                for name in METHODS
            }
            target = lists["paired"]
            for method in ("base", "copy", "target"):
                other = lists[method]
                if not target:
                    continue
                if target.keys() != other.keys():
                    raise ValueError("Incomplete paired comparison")
                x = {k for k, v in target.items() if v.follows()}
                y = {k for k, v in other.items() if v.follows()}
                identical = sum(
                    v.attempts[:2] == other[k].attempts[:2] for k, v in target.items()
                )
                yield (
                    early,
                    group,
                    method,
                    len(target),
                    len(x - y),
                    len(y - x),
                    len(x & y),
                    len(target.keys() - x - y),
                    identical,
                )


def process(part: str, *, score: bool, verify: bool) -> None:
    """Publish the prompts first, then score a separate live run."""
    cases = number.cohort(part)
    questions = prepare(cases)
    prompt_path = OUT / f"{part}.prompts.tsv"
    save(prompt_path, "".join(q.issue() for q in questions), verify=verify or score)
    print(part, len(cases), "articles", len(questions), "questions")
    if not score:
        return
    reply_path = OUT / f"{part}.replies.tsv"
    outcomes = match(questions, decode(questions, reply_path))
    sets = memberships(cases, number.challenge(part, cases))
    scores = tsv(f"early group writer n {COUNTS}", summary(sets, outcomes))
    versus = tsv(
        "early group against n paired_only other_only both neither identical",
        compare(sets, outcomes),
    )
    report(part, "carry.tsv", scores, verify=verify)
    report(part, "carry_comparisons.tsv", versus, verify=verify)
    report(part, "carry.sha256", digest([prompt_path, reply_path]), verify=verify)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("part", choices=SPLITS)
    cli.add_argument("--score", action="store_true")
    cli.add_argument("--verify", action="store_true")
    args = cli.parse_args()
    process(args.part, score=args.score or args.verify, verify=args.verify)
