"""Compare constrained four-word completions on identical articles and controls."""

from __future__ import annotations

import argparse
import csv
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.reading import carry, construct, generation, number
from ai.training.simple.reading.corpus import METHODS, SPLITS, fold, path, words
from ai.training.simple.reading.record import digest, report, tsv

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

    from ai.training.simple.reading.corpus import Key, Words
    from ai.training.simple.reading.number import Exchange

type Choices = dict[str, Decision]
type Subsets = dict[str, set[Key]]


def goal(q: Exchange) -> Words:
    """Reveal the three missing positions before the value only in evaluation."""
    k = q.site.pivot
    if k < 3:
        raise ValueError("No early trial")
    return q.simple[k - 3 : k]


class Decision(NamedTuple):
    """Retain the requested phrase, ordinary origin and operation behind a choice."""

    status: str
    origin: int
    moved: bool
    text: Words

    def check(self, q: Exchange) -> None:
        """Only valid origins may supply the final Mass."""
        if self.status == "ok":
            if (
                not 0 <= self.origin < len(q.source)
                or len(self.text) != 3
                or not number.number(q.source[self.origin])
                or any(map(number.number, self.text))
            ):
                raise ValueError("Invalid completion")
        elif (
            self.status not in {"pass", "tie"}
            or self.text
            or self.origin != -1
            or self.moved
        ):
            raise ValueError("Unexpected answer on a pass")

    def success(self, q: Exchange) -> bool:
        """Require both versions to finish with the exact four words."""
        if self.status != "ok":
            return False
        placed = (
            q.source[self.origin] == q.x and q.change("exchange")[self.origin] == q.y
        )
        if placed != (self.origin == q.site.original):
            raise ValueError("Expected two distinct unique values")
        return placed and self.text == goal(q)

    def flags(self, q: Exchange, attested: set[Words]) -> tuple[bool, ...]:
        """Record a new three-word combination separately from role and movement."""
        ok = self.status == "ok"
        exact = self.success(q)
        new_source = ok and not generation.contained(q.source, self.text)
        new_train = ok and self.text not in attested
        return (
            ok,
            self.status == "pass",
            self.status == "tie",
            self.origin == q.site.original,
            self.text == goal(q),
            exact,
            self.moved,
            exact and self.moved,
            new_source,
            new_train,
            new_source and new_train,
            exact and new_source,
            exact and new_train,
            exact and new_source and new_train,
        )


OUTCOMES = (
    "answered none tied position phrase exact moved exact_moved "
    "outside_source outside_train outside_both exact_outside_source "
    "exact_outside_train exact_outside_both"
)


def decode(queries: dict[int, Exchange], ledger: Path) -> dict[int, Choices]:
    """Demand one checked row per eligible article and procedure."""
    output: dict[int, Choices] = {}
    with ledger.open(encoding="utf-8") as f:
        records = csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE)
        if next(records) != construct.HEADER.split():
            raise ValueError("Unexpected construction fields")
        for row, rule, state, origin, strength, moved, text in records:
            i = int(row)
            answer = Decision(state, int(origin), moved == "1", words(text))
            answer.check(queries[i])
            if (int(strength) > 0) != (state != "pass") or moved not in {"0", "1"}:
                raise ValueError("Unexpected support or movement")
            group = output.setdefault(i, {})
            if rule in group:
                raise ValueError("Repeated response")
            group[rule] = answer
    if output.keys() != queries.keys() or any(
        set(construct.METHODS) != d.keys() for d in output.values()
    ):
        raise ValueError("Incomplete decisions")
    return output


def seen(probes: set[Words]) -> set[Words]:
    """Check full triples everywhere in the Simple training openings, including repeats."""
    matches = set()
    with path("train", "same", "simple.txt").open(encoding="utf-8") as f:
        for line in f:
            tokens = fold(words(line))
            for i in range(len(tokens) - 2):
                triple = tokens[i : i + 3]
                if triple in probes:
                    matches.add(triple)
    return matches


def sets(part: str, eligible: list[Exchange], attested: set[Words]) -> Subsets:
    """Keep the balanced challenge fixed before filtering early-cut availability."""
    groups = carry.memberships(eligible, number.challenge(part, eligible))
    groups = {
        name: ids
        for name, ids in groups.items()
        if name in {"all", "new_4", "new_2", "earlier", "later", "balanced", "both"}
    }
    for q in eligible:
        if q.site.pivot < 3:
            continue
        text = goal(q)
        if not generation.contained(q.source, text):
            groups.setdefault("triple_absent_source", set()).add(q.who)
        if text not in attested:
            groups.setdefault("triple_absent_train", set()).add(q.who)
            if carry.unseen_run(q, 3):
                groups.setdefault("new_4_absent_train", set()).add(q.who)
        if carry.unseen_run(q, 3):
            digits = any(any(c.isdigit() for c in w) for w in text)
            category = "new_4_with_digit" if digits else "new_4_no_digit"
            groups.setdefault(category, set()).add(q.who)
    return groups


def counts(
    questions: dict[int, Exchange],
    decisions: dict[int, Choices],
    groups: Subsets,
    attested: set[Words],
) -> Iterator[Iterable[object]]:
    """Score each method on the very same article sets."""
    for label, keys in groups.items():
        sample = [q for q in questions.values() if q.who in keys]
        if sample:
            for name in construct.METHODS:
                lines = [decisions[q.who.row][name].flags(q, attested) for q in sample]
                yield (
                    label,
                    name,
                    len(lines),
                    *(sum(x) for x in zip(*lines, strict=True)),
                )


def comparisons(
    questions: dict[int, Exchange],
    decisions: dict[int, Choices],
    groups: Subsets,
    live: list[carry.Outcome],
) -> Iterator[Iterable[object]]:
    """Keep comparisons to the less constrained ordinary writers separately labeled."""
    success: dict[str, set[Key]] = {
        method: {q.who for i, q in questions.items() if decisions[i][method].success(q)}
        for method in construct.METHODS
    }
    for name in METHODS:
        rows = {
            item.case.who: item
            for item in live
            if item.method == name and item.early == 3
        }
        if rows.keys() != {q.who for q in questions.values()}:
            raise ValueError("Different question sets")
        success["live_" + name] = {k for k, item in rows.items() if item.follows()}
    for label, keys in groups.items():
        ids = keys & {q.who for q in questions.values()}
        if not ids:
            continue
        x = success[construct.PRINCIPAL] & ids
        for method, answers in success.items():
            if method != construct.PRINCIPAL:
                y = answers & ids
                yield (
                    label,
                    method,
                    len(ids),
                    len(x - y),
                    len(y - x),
                    len(x & y),
                    len(ids - x - y),
                )


def publish(part: str, *, verify: bool) -> None:
    """Record the matched scores alongside the underlying decision digest."""
    cases = number.cohort(part)
    questions = {q.who.row: q for q in cases if q.site.pivot >= 3}
    ledger = construct.OUT / f"{part}.tsv"
    decisions = decode(questions, ledger)
    probes = {goal(q) for q in questions.values()}
    probes.update(
        choice.text
        for row in decisions.values()
        for choice in row.values()
        if choice.text
    )
    attested = seen(probes)
    groups = sets(part, cases, attested)
    performance = tsv(
        f"group method n {OUTCOMES}", counts(questions, decisions, groups, attested)
    )
    prompts = carry.prepare(cases)
    live = carry.match(
        prompts, carry.decode(prompts, carry.OUT / f"{part}.replies.tsv")
    )
    contrasts = tsv(
        "group against n move_only other_only both neither",
        comparisons(questions, decisions, groups, live),
    )
    report(part, "collections.tsv", performance, verify=verify)
    report(part, "collections_changes.tsv", contrasts, verify=verify)
    report(part, "collections.sha256", digest([ledger]), verify=verify)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parts", nargs="+", choices=SPLITS)
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    for split in args.parts:
        publish(split, verify=args.verify)
