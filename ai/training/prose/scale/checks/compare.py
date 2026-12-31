"""Measure same-size contrasts and the consequences of pooling independent articles."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import astuple, dataclass, fields
from typing import TYPE_CHECKING

from ai.training.prose.run import home
from ai.training.prose.scale.checks.claims import Claims
from ai.training.prose.scale.checks.cohort import DENOMINATORS
from ai.training.prose.scale.checks.records import FAMILIES, FREE, Source
from ai.training.prose.scale.checks.union import check

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.scale.checks.records import Ballot, Question, Support, Words
    from ai.training.prose.scale.checks.union import Proof


@dataclass(slots=True)
class Contrast:
    """Keep abstentions and different wrong answers in each comparison."""

    n: int = 0
    same_right: int = 0
    same_wrong: int = 0
    only_a: int = 0
    only_b: int = 0
    neither_different: int = 0

    def add(self, a: Words, b: Words, goal: Words) -> None:
        """Distinguish consensus from simultaneous errors on different outputs."""
        self.n += 1
        if a == b:
            if a == goal:
                self.same_right += 1
            else:
                self.same_wrong += 1
        elif a == goal:
            self.only_a += 1
        elif b == goal:
            self.only_b += 1
        else:
            self.neither_different += 1


@dataclass(slots=True)
class Pooled:
    """Count net new answers separately from a change in which branch wins."""

    n: int = 0
    a_right: int = 0
    b_right: int = 0
    u_right: int = 0
    ab_agree: int = 0
    ab_right: int = 0
    u_equals_a_only: int = 0
    u_equals_b_only: int = 0
    u_new: int = 0
    u_new_right: int = 0
    u_new_lost: int = 0
    u_new_on_agreement: int = 0
    u_lost_any: int = 0
    u_lost_both: int = 0
    u_changed_wider: int = 0
    u_over_wider: int = 0
    wider_over_u: int = 0

    def add(
        self, answers: tuple[Words, Words, Words], goal: Words, orient: int
    ) -> None:
        """Use orient +1 for A wider, -1 for B wider and zero for equal widths."""
        a, b, u = answers
        right_a = a == goal
        right_b = b == goal
        ok = u == goal
        distinct = u not in {a, b}
        self.n += 1
        self.a_right += right_a
        self.b_right += right_b
        self.u_right += ok
        self.ab_agree += a == b
        self.ab_right += right_a and right_b
        self.u_equals_a_only += u == a and a != b
        self.u_equals_b_only += u == b and a != b
        self.u_new += distinct
        self.u_new_right += distinct and ok
        self.u_new_lost += distinct and (right_a or right_b)
        self.u_new_on_agreement += distinct and a == b
        self.u_lost_any += not ok and (right_a or right_b)
        self.u_lost_both += not ok and right_a and right_b
        if orient:
            longer = a if orient > 0 else b
            if u != longer:
                self.u_changed_wider += 1
                self.u_over_wider += ok
                self.wider_over_u += longer == goal


type Cases = tuple[tuple[str, str], ...]
type Pairs = dict[tuple[str, ...], Contrast]
type Changes = dict[tuple[str, ...], Pooled]


def voted(a: Support, b: Support, *, column: bool) -> Cases:
    """Orient the two draws by their pre-answer literal evidence alone."""
    out = [("all", "-")]
    if not a.width and not b.width:
        out.append(("none", "-"))
    elif not a.width or not b.width:
        out.append(("only", "a" if a.width else "b"))
    elif a.width != b.width:
        side = "a" if a.width > b.width else "b"
        out.append(("wider", side))
        if (a.width - b.width) * (a.sites - b.sites) < 0:
            out.append(("wider_fewer_sites", side))
    else:
        out.append(("equal_width", "-"))
        if a.pages != b.pages:
            side = "a" if a.pages > b.pages else "b"
            out.append(("more_pages", side))
            if a.sites == b.sites:
                out.append(("more_pages_same_sites", side))
            if (a.pages - b.pages) * (a.sites - b.sites) < 0:
                out.append(("more_pages_fewer_sites", side))
        va, vb = (a.first, b.first) if column else (a.whole, b.whole)
        if va != vb:
            side = "a" if va > vb else "b"
            out.append(("more_votes", side))
            if a.sites == b.sites:
                out.append(("more_votes_same_sites", side))
    return tuple(out)


def targets(goal: Words) -> Iterator[tuple[str, Words]]:
    """Count the same prompts even when a writer abstains or predicts an early End."""
    yield "next", goal[:1]
    if len(goal) >= 6 and goal[5]:
        yield "six", goal[:6]
    yield "through", goal[:6]


def pairs(data: Pairs, q: Question, group: dict[str, Ballot]) -> None:
    """Account for equal-fraction draws on every primary article."""
    scopes = ("all", "clear") if q.clear else ("all",)
    for d in DENOMINATORS:
        a, b = group[f"a{d}"], group[f"b{d}"]
        by_column = voted(a.record, b.record, column=True)
        by_whole = voted(a.record, b.record, column=False)
        for endpoint, goal in targets(q.target):
            column = endpoint == "next"
            cases = by_column if column else by_whole
            for family in FAMILIES:
                name = family + "_col" if column else family
                va, vb = a.issued[name], b.issued[name]
                if column:
                    va, vb = va[:1], vb[:1]
                for scope in scopes:
                    for condition, side in cases:
                        data[(str(d), scope, name, endpoint, condition, side)].add(
                            va, vb, goal
                        )


def pooled(
    data: Changes, q: Question, group: dict[str, Ballot], part: str, proof: Proof
) -> None:
    """Distinguish a pooled answer from choosing either smaller writer."""
    a, b, u = group["a2"], group["b2"], group["full"]
    orient = a.record.width - b.record.width
    conditions = ["all", proof.width]
    if proof.width == "same":
        conditions.append("split" if proof.split >= 0 else "shared_path")
    for endpoint, goal in targets(q.target):
        col = endpoint == "next"
        for family in FAMILIES:
            name = family + "_col" if col else family
            choices = a.issued[name], b.issued[name], u.issued[name]
            if col:
                choices = choices[0][:1], choices[1][:1], choices[2][:1]
            for k in conditions:
                data[(part, name, endpoint, k)].add(choices, goal, orient)


def long(data: Pairs, q: Question, group: dict[str, dict[str, Words]]) -> None:
    """Keep the preselected eighth of the primary sample isolated."""
    scopes = ("all", "clear") if q.clear else ("all",)
    for d in DENOMINATORS:
        a, b = group[f"a{d}"], group[f"b{d}"]
        for k in (6, 12, 24, 36, 0):
            if k and (k > len(q.target) or not q.target[k - 1]):
                continue
            label = str(k) if k else "through"
            end = k or 36
            for rule in FREE:
                u, v = a[rule][:end], b[rule][:end]
                for scope in scopes:
                    data[(str(d), scope, rule, label, "all", "-")].add(
                        u, v, q.target[:end]
                    )


def write(table: Pairs | Changes, headers: tuple[str, ...], path: Path) -> None:
    """Keep zeros in the body and omit cells without any opportunities."""
    first = next(iter(table.values()))
    with path.open("w", encoding="ascii", newline="") as f:
        rows = csv.writer(f, delimiter="\t", lineterminator="\n")
        rows.writerow((*headers, *(field.name for field in fields(first))))
        for key, record in sorted(table.items()):
            rows.writerow((*key, *astuple(record)))


def flags(c: Counter[str], proof: Proof) -> None:
    """Count every theorem checked, including the first split after a shared path."""
    c["n"] += 1
    for name in ("absent", "only", "wider", "same"):
        c[name] += int(proof.width == name)
    c["split"] += proof.split >= 0
    c["split_later"] += proof.split > 0
    c["third"] += proof.third
    c["third_later"] += proof.split > 0 and proof.third
    c["new_whole"] += proof.novel_whole
    c["new_column"] += proof.novel_column


def run(base: Path, split: str) -> None:
    """Reconcile every main and additional answer with the union implications."""
    reader = Source(base, split)
    out = reader.scale / "checks" / split
    out.mkdir(parents=True, exist_ok=True)
    comparisons: Pairs = defaultdict(Contrast)
    combining: Changes = defaultdict(Pooled)
    claims = Claims()
    duty: dict[str, Counter[str]] = {"main": Counter(), "dense": Counter()}
    for part, counters in duty.items():
        for index, (q, ballots) in enumerate(reader.direct(part)):
            proof = check(ballots["a2"], ballots["b2"], ballots["full"])
            flags(counters, proof)
            claims.observe(q, part, index, ballots, proof)
            if part == "main":
                pairs(comparisons, q, ballots)
            pooled(combining, q, ballots, part, proof)
        print(part, dict(counters), flush=True)
    claims.write(out)
    for q, drafts in reader.free():
        long(comparisons, q, drafts)
    write(
        comparisons,
        ("denominator", "scope", "rule", "endpoint", "condition", "preferred"),
        out / "pairs.tsv",
    )
    write(combining, ("sample", "rule", "endpoint", "condition"), out / "pooled.tsv")
    with (out / "checked.tsv").open("w", encoding="ascii") as f:
        print("sample", *duty["main"], sep="\t", file=f)
        for name, counts in duty.items():
            print(name, *(counts[k] for k in duty["main"]), sep="\t", file=f)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    run(home(pilot=args.pilot), args.split)
