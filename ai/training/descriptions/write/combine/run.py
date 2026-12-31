"""Join two independently placed intervals and compare all four choices."""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from typing import TYPE_CHECKING

from ai.training.descriptions.write.channel import Trial, issue
from ai.training.descriptions.write.combine.ledger import (
    CONTROLS,
    WRITERS,
    cases,
)
from ai.training.descriptions.write.direction.novel import opportunities
from ai.training.descriptions.write.encode import root
from ai.training.descriptions.write.run import CHECKS
from ai.training.descriptions.write.score import Answer, Figures, articles

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.descriptions.write.combine.ledger import (
        TrialRow,
    )
    from ai.training.descriptions.write.direction.novel import Target


type Summary = dict[tuple[str, str, str], Figures]


def labels(row: TrialRow, name: str, profile: Target) -> Iterator[str]:
    """Identify disjoint placements, signed order and lexical cases after writing."""
    yield "offered"
    if profile.fresh():
        yield "unseen_target"
        if profile.pieces >= 3:
            yield "three_pieces"
    if name == "repair":
        change = row.repair
        if not change.familiar:
            yield "no_ordinary"
        if change.w != change.v:
            yield "unequal"
        if all(w.isalpha() for w in row.prompt[change.x : change.x + change.w]):
            yield "letters"
        return
    yield from placements(row, name)


def placements(row: TrialRow, name: str) -> Iterator[str]:
    """Separate the effects of changing the order or the widths of two slots."""
    p = row.pairs[name]
    yield "ordinary" if p.familiar else "no_ordinary"
    yield "crossed" if p.x > p.z else "same_order"
    if p.u != p.k or p.w != p.v:
        yield "unequal"
    if p.supporters > 1:
        yield "several_pairs"
    if not p.gap:
        yield "adjacent"
    if not p.broken:
        yield "intact"
    new = (*row.prompt[p.x : p.x + p.w], *row.prompt[p.z : p.z + p.u])
    if all(w.isalpha() for w in new):
        yield "letters"
    t = row.replies[name].words[p.a : p.a + p.width]
    if not any(c.isalpha() for w in t for c in w):
        yield "origin_no_letters"
    if name == "formed":
        yield (
            "reachable"
            if row.replies[name] != row.replies["exclusive"]
            else "unreachable"
        )


def contrasts(name: str) -> tuple[str, ...]:
    """Use only controls defined at the same admitted opportunity."""
    if name == "repair":
        return ("repair_supplier", "repair_shift")
    if name == "joined":
        return ()
    return tuple(f"{name}_{control}" for control in CONTROLS)


def include(summary: Summary, row: TrialRow, profile: Target, truth: Answer) -> None:
    """Keep all issued answers, abstentions and unchanged fallbacks separately."""
    original = row.replies["selected"]
    for name in WRITERS:
        predicted = row.replies[name]
        active = row.active(name)
        summary[(name, "issued", "selected")].add(row.page, truth, predicted, original)
        summary[(name, "fallback", "selected")].add(
            row.page, truth, predicted if active else original, original
        )
        if not active:
            continue
        for group in labels(row, name, profile):
            summary[(name, group, "selected")].add(row.page, truth, predicted, original)
            if group in {"offered", "unseen_target", "letters"}:
                for compare in contrasts(name):
                    summary[(name, group, compare)].add(
                        row.page, truth, predicted, row.replies[compare]
                    )


def write(path: Path, summary: Summary) -> None:
    """Write comparisons with a check on the accounting of fallback successes."""
    with path.open("w", encoding="utf-8", newline="") as f:
        table = csv.writer(f, delimiter="\t", lineterminator="\n")
        table.writerow(["rule", "group", "prior", *Figures().record()])
        for key, values in sorted(summary.items()):
            table.writerow([*key, *values.record().values()])
    for name in WRITERS:
        issued = summary[(name, "issued", "selected")]
        offered = summary[(name, "offered", "selected")]
        fallback = summary[(name, "fallback", "selected")]
        if issued.exact != offered.exact or issued.pass_count + offered.n != issued.n:
            raise ValueError("Uncounted prompts")
        if (offered.gains, offered.losses) != (fallback.gains, fallback.losses):
            raise ValueError("Fallback changed an unissued answer")


def evaluate(base: Path, split: str, *, pilot: bool = False) -> Summary:
    """Use the separate inventory only after all replies have been written."""
    reference = CHECKS / "pilot" if pilot else CHECKS
    summary: Summary = defaultdict(Figures)
    with (reference / f"{split}.truth.tsv").open(encoding="utf-8") as f:
        inputs = zip(
            cases(base, split, pilot=pilot),
            opportunities(f),
            articles(split, pilot=pilot),
            strict=True,
        )
        for row, target, (paragraph, short) in inputs:
            if paragraph != row.prompt:
                raise ValueError("Prompt mismatch")
            if paragraph and short:
                include(summary, row, target, Answer("end", short))
    write(base / "combine" / f"{split}.combine.tsv", summary)
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("issue", "score"))
    parser.add_argument("--split", choices=("dev", "test"), default="dev")
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("Use dev for the rehearsal")
    main = root(pilot=args.pilot)
    if args.action == "issue":
        source = CHECKS / "pilot" if args.pilot else CHECKS
        issue(
            main,
            source / f"{args.split}.blank.tsv",
            main / "combine",
            Trial(args.split),
            area="combine",
        )
    else:
        results = evaluate(main, args.split, pilot=args.pilot)
        for (method, panel, before), counts in sorted(results.items()):
            if (
                panel in {"offered", "unseen_target", "letters", "fallback"}
                and before == "selected"
            ):
                print(
                    method, panel, counts.n, counts.exact, counts.gains, counts.losses
                )
