"""Compute paired controls after removing repeated templates and old passages."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from typing import TYPE_CHECKING

from ai.training.revisions.movement.data import COHORTS
from ai.training.revisions.movement.frames import END, START, loose
from ai.training.revisions.movement.neighbor.moving import Changes
from ai.training.revisions.movement.run import Experiment
from ai.training.revisions.movement.score import Summary, read_choices, results, table
from ai.training.revisions.movement.write import Writer, bounded, count, surface

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.revisions.movement.data import Pieces, Words
    from ai.training.revisions.movement.score import Result, Row


def policies(trial: Experiment, writer: Writer) -> dict[str, list[Pieces]]:
    """Find dominant templates from trained IDs on the answer ledger alone."""
    votes: defaultdict[str, Counter[Pieces]] = defaultdict(Counter)
    with trial.ledger.open(encoding="ascii") as f:
        for i, line in enumerate(f):
            c = read_choices(line, i)
            for rule in ("all", "whole"):
                choice = c[rule]
                if not choice:
                    continue
                frame = writer.prior.rules[choice.rule]
                key = loose(frame.frame.parts)
                votes[rule][key] += 1
                if rule == "all" and 2 * frame.pages > writer.prior.pages[choice.rule]:
                    votes["majority"][key] += 1
    return {name: [p for p, _ in c.most_common(5)] for name, c in votes.items()}


def offers(row: Row) -> Iterator[tuple[str, Result]]:
    """Consider the unconditional, majority and whole-paragraph decisions separately."""
    r = row.replies["all"]
    if r:
        yield "all", r
        if r.majority:
            yield "majority", r
    r = row.replies["whole"]
    if r:
        yield "whole", r


def distinct(source: Words, r: Result) -> bool:
    """All four interventions must differ from one another and be absent locally."""
    p = r.p
    variants = {p.new, p.original_order, p.original_surround, p.facing}
    if len(variants) != 4:
        return False
    raw = surface((START, *source, END))
    return not any(count(raw, bounded(source, r.choice.at, p, z)) for z in variants)


def groups(row: Row, r: Result, top: list[Pieces]) -> Iterator[str]:
    """Expose concentration before assessing whether a policy generalizes."""
    yield "issued"
    key = loose(r.p)
    if key in top:
        yield f"top_{top.index(key) + 1}"
    else:
        yield "without_five"
    if key != top[0]:
        yield "without_one"
    old = surface(row.pair.old)
    if count(old, r.p.old) == 1 and not count(old, r.p.new):
        yield "interior"
        later = surface(row.pair.new)
        if count(later, r.p.new):
            yield "interior_recovered"
        if count(later, r.p.old):
            yield "interior_retained"
    if distinct(row.pair.old, r):
        yield "four_distinct"
        if all(w.isalpha() for w in (*r.p.x, *r.p.y)):
            yield "four_letters"


def digest(text: Words) -> bytes:
    """Tokens and space-joined Collections cannot include a tab."""
    return sha256("\t".join(text).encode()).digest()


def summarize(trial: Experiment) -> None:
    """Keep the overlap with leads distinct from coverage in the body of an article."""
    writer = Writer(trial.movements)
    top = policies(trial, writer)
    totals: defaultdict[tuple[str, ...], Summary] = defaultdict(Summary)
    for policy in ("all", "majority", "whole"):
        totals[(policy, "issued")] = Summary()
    seen: defaultdict[tuple[str, str], set[bytes]] = defaultdict(set)
    lead = Experiment("leads", trial.split, trial.pilot)
    recurring = Changes(lead.movements).task.origins
    with lead.paired(lead.split).open("rb") as source:
        old_leads = {int(line.split(b"\t", 3)[2]) for line in source}
    for row in results(trial, writer):
        for name, r in offers(row):
            for g in groups(row, r, top[name]):
                totals[(name, g)].add(row, r)
            if trial.cohort == "pairs" and row.pair.ref.old_row not in old_leads:
                totals[(name, "body")].add(row, r)
            if recurring.isdisjoint(r.p.old) and recurring.isdisjoint(r.p.new):
                totals[(name, "without_origins")].add(row, r)
            for key, chunk in (
                ("exchange", (*r.p.old, "_", *r.p.new)),
                ("source", bounded(row.pair.old, r.choice.at, r.p, r.p.old)),
                ("paragraph", row.pair.old),
                ("family", tuple(" ".join(group) for group in loose(r.p))),
            ):
                # Separate Collection boundaries, including empty connectors.
                checked = digest(chunk)
                if checked not in seen[(name, key)]:
                    seen[(name, key)].add(checked)
                    totals[(name, "first_" + key)].add(row, r)
    for s in totals.values():
        s.page(-1)
    prefix = trial.directory / trial.split
    table(prefix.with_suffix(".robust.tsv"), totals, "policy\tgroup")
    with prefix.with_suffix(".families.tsv").open("w", encoding="utf-8") as f:
        print(
            "policy", "rank", "U", "X", "M", "Y", "V", "P", "N", "Q", sep="\t", file=f
        )
        for name, leaders in sorted(top.items()):
            for i, k in enumerate(leaders, start=1):
                print(name, i, *(" ".join(w) for w in k), sep="\t", file=f)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cohort", choices=COHORTS)
    parser.add_argument("--split", choices=("dev", "test"), default="dev")
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split == "test":
        parser.error("The pilot uses only development")
    summarize(Experiment(args.cohort, args.split, args.pilot))
