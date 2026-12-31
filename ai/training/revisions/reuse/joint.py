"""Check whether two nearby changes travel as one Collection."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from itertools import pairwise
from typing import TYPE_CHECKING, NamedTuple

from ai.training.revisions.reuse.background import key
from ai.training.revisions.reuse.choices import whole
from ai.training.revisions.reuse.exchange import DEPTH, columns, tokens
from ai.training.revisions.reuse.issue import decode, folder, shards, verified, write
from ai.training.revisions.reuse.measure import Match
from ai.training.revisions.reuse.reveal import joined
from ai.training.revisions.reuse.score import table

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.revisions.reuse.exchange import Passage, Words
    from ai.training.revisions.reuse.issue import Written
    from ai.training.revisions.reuse.writer import Offer

STATES = ("keep", "left", "right", "both")
type Selection = tuple[str, str]


class Options(NamedTuple):
    """The complete four alternatives at one adjacent pair in old order."""

    page: int
    row: int
    site: int
    full: list[str]
    local: list[str]
    signed: int
    positions_only: int

    def proposals(self) -> dict[str, int]:
        """Compare withholding a partial change with extending it to both places."""
        return {
            **{name: i for i, name in enumerate(STATES)},
            "signed": self.signed,
            "hold": 3 if self.signed == 3 else 0,
            "complete": 3 if self.signed else 0,
            "positions_only": self.positions_only,
        }


def categories(source: Passage, here: Words, a: Offer, b: Offer) -> tuple[str, ...]:
    """Distinguish agreement on the interval from agreement on displacement."""
    if a.donor or b.donor or a.stop > b.i:
        raise ValueError("Use disjoint offers from the introduction")
    gap = b.i - a.stop
    if gap >= DEPTH or a.x == b.x:
        return ()
    i = a.donor_i + len(a.x)
    j = a.donor_j + len(a.y)
    if b.donor_i - i != gap or b.donor_j - j != gap:
        return ("moved",)
    middle = here[a.stop : b.i]
    agrees = source.old[i : b.donor_i] == middle == source.new[j : b.donor_j]
    return "distance", "bridge" if agrees else "different"


def options(record: Written, i: int, k: int, row: Words) -> Options:
    """Repeat the old material between and outside the two variable intervals."""
    draft = record.proposals[i]
    a, b = draft.offers[k : k + 2]
    lhs = tuple(reversed(columns(row, a.i, len(a.x)).left[:2]))
    rhs = columns(row, b.i, len(b.x)).right[:2]
    inside = row[a.stop : b.i]
    complete: list[str] = []
    adjacent: list[str] = []
    for state in range(4):
        replacement = (
            *(a.y if state & 1 else a.x),
            *inside,
            *(b.y if state & 2 else b.x),
        )
        complete.append(key((*row[: a.i], *replacement, *row[b.stop :])))
        adjacent.append(" " + key((*lhs, *replacement, *rhs)) + " ")

    def mask(rule: str) -> int:
        u, v = draft.assignments[rule][k : k + 2]
        return int(u == a.y) + 2 * int(v == b.y)

    return Options(
        record.article.head.page,
        i,
        k,
        complete,
        adjacent,
        mask("signed"),
        mask("positions_only"),
    )


def select(record: Written) -> Iterator[tuple[Selection, Options]]:
    """First eligible pair per page and comparison, chosen without any outcomes."""
    seen: set[Selection] = set()
    for i, draft in record.proposals.items():
        if len(draft.offers) < 2:
            continue
        row = tokens(record.article.following[i])
        for k, (a, b) in enumerate(pairwise(draft.offers)):
            groups = categories(record.article.head.passage, row, a, b)
            if not groups:
                continue
            item = options(record, i, k, row)
            scopes = ["all"]
            if item.signed in {1, 2}:
                scopes.append("partial")
            if item.positions_only in {1, 2}:
                scopes.append("partial_positions")
            for g in groups:
                for scope in scopes:
                    if (g, scope) not in seen:
                        seen.add((g, scope))
                        yield (g, scope), item


def label(earlier: str, newer: str, alternatives: list[str]) -> str:
    """Require exactly one arrangement with fixed outer positions."""

    def check(body: str) -> int:
        matches = [i for i, s in enumerate(alternatives) if s in body]
        if len(matches) != 1:
            return -1
        index = matches[0]
        s = alternatives[index]
        return index if body.find(s, body.find(s) + 1) < 0 else -1

    if check(earlier) == 0 and (idx := check(newer)) >= 0:
        return STATES[idx]
    return "unresolved"


def requests(work: Path, n: int) -> Iterator[tuple[int, bytes]]:
    """Choose the comparisons from the existing blind ledger alone."""
    for k in range(n):
        for line in verified(work, "issued", k):
            record = decode(line)
            items = list(select(record))
            if items:
                page = record.article.head.page
                content = json.dumps(
                    [page, items], ensure_ascii=False, separators=(",", ":")
                )
                yield page, (content + "\n").encode()


def score(work: Path, n: int) -> None:
    """Score actual decisions at the two sites. Keep the remaining paragraph old."""
    stats: dict[Selection, Counter[str]] = defaultdict(Counter)
    methods: dict[tuple[str, str, str], Counter[str]] = defaultdict(Counter)
    sealed: dict[int, list[tuple[Selection, Options]]] = {}
    for k in range(n):
        for line in verified(work, "joint", k):
            p, content = json.loads(line)
            if p in sealed:
                raise ValueError("Duplicate page")
            sealed[p] = [((g, s), Options(*item)) for (g, s), item in content]
    for record, truth in joined(work, n, paired=False):
        batch = sealed.pop(truth.page, None)
        if batch is None:
            continue
        old = record.article.following
        before, after = whole(old), whole(truth.body)
        match = Match(old, truth.body, paired=False)
        for group, x in batch:
            if x.page != truth.page or x.full[0] != old[x.row]:
                raise ValueError("Wrong page or source interval")
            correct = label(before, after, x.local)
            stats[group][correct] += 1
            for name, state in x.proposals().items():
                t = methods[(*group, name)]
                if state:
                    v = match.score({x.row: x.full[state]})
                    t.update(changed=1, gains=v.gains, losses=v.losses)
                if correct == STATES[state]:
                    t["right"] += 1
    if sealed:
        raise ValueError("Missing references")
    table(
        work / "joint.tsv",
        "group scope pages keep left right both unresolved",
        (
            (*g, t.total(), *(t[s] for s in (*STATES, "unresolved")))
            for g, t in sorted(stats.items())
        ),
    )
    table(
        work / "joint_rows.tsv",
        "group scope method pages local_hits changed gains losses",
        (
            (
                g,
                s,
                m,
                stats[(g, s)].total(),
                t["right"],
                t["changed"],
                t["gains"],
                t["losses"],
            )
            for (g, s, m), t in sorted(methods.items())
        ),
    )


def main() -> None:
    """Run the development diagnosis or the reserve check."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sample", choices=("dev", "reserve"))
    parser.add_argument("step", choices=("issue", "score"))
    args = parser.parse_args()
    work = folder(args.sample, paired=False)
    n = shards(args.sample)
    if args.step == "issue":
        write(requests(work, n), n, work, "joint")
    else:
        score(work, n)


if __name__ == "__main__":
    main()
