"""Locate unavailable, tied and outranked answers among the offered Collections."""

from __future__ import annotations

import argparse
import csv
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.reading import carry, construct, construction, number
from ai.training.simple.reading.corpus import DATA, SPLITS
from ai.training.simple.reading.record import digest, report, save, tsv

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.simple.reading.construct import (
        Proposal,
        Question,
        Training,
        Witnesses,
    )
    from ai.training.simple.reading.number import Exchange

OUT = DATA / "competition"
MODES = (construct.PRINCIPAL, "fixed")
type Trace = dict[Proposal, tuple[int, bool]]
type Original = tuple[str, int, int, int, str]


class Offers(NamedTuple):
    """Keep the legal proposals apart from knowledge of the correct position."""

    original: construct.Choice
    changed: construct.Choice
    moving: construct.Choice
    plans: Trace


def offers(q: Question, table: Witnesses) -> Offers:
    """Replay all three procedures without giving any of them the hidden value."""
    all_choices = construct.Choice()
    changed = construct.Choice()
    moving = construct.Choice()
    known: Trace = {}
    prior = construct.support(table.prefix, q.before)
    for index, source in q.options:
        visible = dict(source)
        for terms, n in construct.support(table.source, source).items():
            out = construct.apply(terms, visible, table.source)
            if out is None or not out.licensed:
                continue
            proposal = construct.Proposal(index, out.words)
            score = n + prior[terms]
            previous, moved = known.get(proposal, (0, False))
            known[proposal] = (max(score, previous), moved or out.moved)
            all_choices.offer(score, proposal, moved=out.moved)
            if out.words != tuple(visible.get(i) for i in construct.OFFSETS):
                changed.offer(score, proposal, moved=out.moved)
                if out.moved:
                    moving.offer(score, proposal, moved=True)
    return Offers(all_choices, changed, moving, known)


def assess(
    q: Exchange, method: str, proposals: Offers, check: Original
) -> tuple[int, ...]:
    """Reveal the desired Collection and position only after checking the replay."""
    base = proposals.original
    if base.result() != check:
        raise ValueError(("Changed competition", q.who, method))
    answer = construct.Proposal(q.site.original, construction.goal(q))
    support, movement = proposals.plans.get(answer, (0, False))

    def chosen(choice: construct.Choice) -> bool:
        return not choice.tied and choice.proposal == answer

    unavailable = support == 0
    lost = 0 < support < base.support
    tied = support > 0 and support == base.support and base.tied
    exact = chosen(base)
    if unavailable + lost + tied + exact != 1:
        raise ValueError("Missing or ambiguous decomposition")
    source_known = construct.Choice()
    for plan, (n, moved) in proposals.plans.items():
        if plan.origin == answer.origin:
            source_known.offer(n, plan, moved=moved)
    row = [
        len(proposals.plans),
        int(unavailable),
        int(lost),
        int(tied),
        int(exact),
        int(movement),
        int(chosen(source_known)),
    ]
    for decision in (proposals.original, proposals.changed, proposals.moving):
        success = chosen(decision)
        row.extend(
            (
                int(not decision.tied and bool(decision.proposal)),
                int(success),
                int(success and not exact),
                int(exact and not success),
            )
        )
    return tuple(row)


HEADER = (
    "proposals unavailable lost tie exact possible_movement position_given "
    "base_answers base_exact base_gain base_loss "
    "changed_answers changed_exact changed_gain changed_loss "
    "moving_answers moving_exact moving_gain moving_loss"
)


def load(part: str) -> dict[tuple[int, str], Original]:
    """Check every step against the earlier production run."""
    records = {}
    with (construct.OUT / f"{part}.tsv").open(encoding="utf-8") as f:
        data = csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE)
        if next(data) != construct.HEADER.split():
            raise ValueError("Unexpected original schema")
        for who, name, status, origin, strength, moved, text in data:
            if name in MODES:
                records[(int(who), name)] = (
                    status,
                    int(origin),
                    int(strength),
                    int(moved),
                    text,
                )
    return records


def witness_tables(training: list[Training]) -> Iterator[tuple[str, Witnesses]]:
    """Build the two relevant tables once for all supplied questions."""
    for method in MODES:
        observations = construct.Observed()
        for page in training:
            observations.add(page, method)
        yield method, construct.Witnesses.create(observations, 2)


def groups(cases: list[Exchange]) -> dict[str, set[int]]:
    """Use prior author evidence only to label subsets after scoring."""
    seen = construction.seen({construction.goal(q) for q in cases})
    selected: dict[str, set[int]] = {"all": {q.who.row for q in cases}}
    for q in cases:
        if carry.unseen_run(q, 3):
            selected.setdefault("new_4", set()).add(q.who.row)
        if construction.goal(q) not in seen:
            selected.setdefault("triple_absent_train", set()).add(q.who.row)
            if carry.unseen_run(q, 3):
                selected.setdefault("new_4_absent_train", set()).add(q.who.row)
    return selected


def summarize(
    cases: list[Exchange],
    data: dict[tuple[int, str], tuple[int, ...]],
) -> Iterator[Iterable[object]]:
    """Compare stricter requests and quantify the costs on all articles."""
    for group, ids in groups(cases).items():
        for name in MODES:
            rows = [data[(i, name)] for i in ids]
            totals = [sum(row) for row in zip(*rows, strict=True)]
            if name == "fixed":
                if any(totals[-4:-1]):
                    raise ValueError("Unexpected movement in the fixed condition")
                yield group, name, len(ids), *totals[:-4], "-", "-", "-", "-"
            else:
                yield group, name, len(ids), *totals


def publish(parts: list[str], *, verify: bool) -> None:
    """Replay decisions and publish the account of each possible failure."""
    eligible = {
        part: [q for q in number.cohort(part) if q.site.pivot >= 3] for part in parts
    }
    check = {part: load(part) for part in parts}
    records: dict[str, dict[tuple[int, str], tuple[int, ...]]] = {p: {} for p in parts}
    for name, table in witness_tables(construct.evidence()):
        print(name, flush=True)
        for part in parts:
            for q in eligible[part]:
                prefix = q.simple[: q.site.pivot - 3]
                question = construct.Question.ask(q.who.row, q.source, prefix)
                proposals = offers(question, table)
                key = (q.who.row, name)
                records[part][key] = assess(q, name, proposals, check[part][key])
    for part in parts:
        data = records[part]
        if data.keys() != check[part].keys():
            raise ValueError("Incomplete replay")
        ledger = OUT / f"{part}.tsv"
        raw = tsv(
            "row method " + HEADER, ((*key, *result) for key, result in data.items())
        )
        save(ledger, raw, verify=verify)
        results = tsv("group method n " + HEADER, summarize(eligible[part], data))
        report(part, "competition.tsv", results, verify=verify)
        report(part, "competition.sha256", digest([ledger]), verify=verify)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("parts", nargs="+", choices=SPLITS)
    cli.add_argument("--verify", action="store_true")
    args = cli.parse_args()
    publish(args.parts, verify=args.verify)
