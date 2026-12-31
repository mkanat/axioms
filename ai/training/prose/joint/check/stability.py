"""Compare fixed ways of keeping a change at the openings sampled for changing One."""

from __future__ import annotations

import argparse
import csv
import mmap
import subprocess
from bisect import bisect_left, bisect_right
from collections import defaultdict
from itertools import groupby
from math import fsum
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.joint.check.collect import SAMPLE, Corpus, words
from ai.training.prose.joint.check.constraint import ROW as HIDDEN
from ai.training.prose.joint.check.constraint import Vote, distances
from ai.training.prose.joint.check.deletion import ROW as DELETIONS
from ai.training.prose.joint.check.deletion import Case
from ai.training.prose.joint.check.hold import NAMES, Group, exclusions
from ai.training.prose.joint.check.mirror import Comparison, Trial, triggered
from ai.training.prose.joint.check.orders import sample
from ai.training.prose.joint.check.replay import (
    CHOICES,
    HERE,
    RESULT,
    ROW_BYTES,
    Record,
)
from ai.training.prose.joint.check.sample import RECORD

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.joint.check.orders import Query

type Replies = dict[str, int]
type Evidence = tuple[int, ...]
FIELDS = (
    "cut",
    "W",
    "d",
    "rank",
    "votes",
    "total",
    "tie",
    "choices",
    "literal_tie",
    "literal_single",
)
CHECKS = (
    "keep_joint",
    "keep_each",
    "keep_pass",
    "extra_match",
    "policy_primary",
    "policy_repeated",
    "policy_majority",
    "policy_tied",
    "policy_backed",
    "policy_longer",
    "policy_anywhere",
    "policy_agree",
    "policy_add",
    "two_sites",
    "two_articles",
    "still_site",
    "still_article",
    *(f"hold_{x}" for x in NAMES),
)


def recorded(source: Corpus, queries: list[Query]) -> Iterator[tuple[Replies, Replies]]:
    """Run all twelve official policies at the selected rows via their real implementation."""
    allowed: dict[int, int] = dict(
        SAMPLE.iter_unpack((source.work / "sample").read_bytes())
    )
    records = words(source.ledger / f"{source.split}.rows")
    raw = []
    request = bytearray()
    for q in queries:
        i = 32 * (allowed[q.n] - 1)
        row = records[i : i + 32].tobytes()
        if len(row) != ROW_BYTES:
            raise ValueError("Missing writer record")
        raw.append(
            {
                f"vote_{name}": int(RESULT.unpack_from(row, 8 + RESULT.size * j)[0])
                for j, name in enumerate(CHOICES)
            }
        )
        request.extend(row)
        request.extend(source.one[8 * q.n : 8 * q.n + 8].tobytes())
    binary = source.work / "controls"
    subprocess.run(
        [
            "g++",
            "-O3",
            "-Wall",
            "-Wextra",
            "-Werror",
            "-std=c++20",
            HERE / "stability.cpp",
            "-o",
            binary,
        ],
        check=True,
    )
    lines = (
        subprocess.check_output([binary], input=bytes(request))
        .decode("ascii")
        .splitlines()
    )
    policies = ["policy_" + key for key in lines[0].split()]
    for q, votes, line in zip(queries, raw, lines[1:], strict=True):
        n, *sites = map(int, line.split())
        if n != q.n or sites[0] != q.ordinary.address:
            raise ValueError("Different primary record")
        yield votes, dict(zip(policies, sites, strict=True))


def spellings(context: memoryview[int], q: Query, sites: Replies, old: int) -> Replies:
    """Look up candidate spellings in the audit intervals. No new training sources."""
    offsets = context[::RECORD]
    lookup: dict[int, int] = {0: old}
    for site in set(sites.values()) - {0}:
        i = bisect_left(offsets, site - q.distance)
        start = i * RECORD + 8
        observed = context[start : start + q.distance + 1]
        if (
            offsets[i] != site - q.distance
            or observed[0] != q.prefix[-q.distance]
            or not all(observed[:-1])
        ):
            raise ValueError("Position outside the retained interval")
        lookup[site] = observed[-1]
    return {key: lookup[site] for key, site in sites.items()}


def stable(q: Query, old: int, hidden: list[Vote]) -> Replies:
    """Check the original decision with the smaller and single-position votes."""
    if tuple(v.distance for v in hidden) != (0, *distances(q)):
        raise ValueError("Wrong position set")
    joint = hidden[0].y
    each = all(v.y == q.primary for v in hidden[1:])
    passed = all(triggered(v.ballot.rank, q.width) for v in hidden[1:])
    margin = q.ordinary.rank // 8 + 1 >= q.width + 3
    outcome = Trial(
        q.n,
        q.distance,
        q.ordinary,
        q.reflected,
        left=True,
        right=triggered(q.reflected.rank, q.width),
    )
    holds = {
        "hold_" + name: old if remove else q.primary
        for name, remove in zip(NAMES, exclusions(outcome, q.prefix), strict=True)
    }
    return {
        "one": old,
        "keep_joint": q.primary if joint == q.primary else old,
        "keep_each": q.primary if each else old,
        "keep_pass": q.primary if each and passed else old,
        "extra_match": q.primary if margin else old,
        "raw_joint": joint,
        **holds,
    }


def evidence(q: Query, one: memoryview[int]) -> Evidence:
    """Keep the characteristics of the two original ballots before any outcome check."""
    b = q.ordinary
    return (
        q.n,
        q.width,
        q.distance,
        b.rank,
        b.votes,
        b.total,
        b.tie,
        b.choices,
        int(bool(one[8 * q.n + 7] & 4)),
        int(one[8 * q.n + 6] == 1),
    )


def small_votes(source: Corpus) -> Iterator[tuple[int, list[Vote]]]:
    """Read each smaller vote in its original order."""
    data = HIDDEN.iter_unpack((source.work / "constraint").read_bytes())
    for n, rows in groupby(data, key=lambda r: int(r[0])):
        yield n, [Vote(r[1], r[2], r[3], Record(*r[4:])) for r in rows]


def issue(source: Corpus) -> None:
    """Publish the complete comparison table before reading continuations."""
    queries = list(sample(source))
    context = words(source.work / "contexts")
    previous = words(source.work / "original")
    deletions = DELETIONS.iter_unpack((source.work / "deletions").read_bytes())
    inputs = zip(
        queries, recorded(source, queries), deletions, small_votes(source), strict=True
    )
    with (source.work / "stability.tsv").open("w", encoding="utf-8", newline="") as out:
        writer = csv.writer(out, delimiter="\t", lineterminator="\n")
        header: list[str] = []
        for q, (raw, policies), deletion, (n, changed) in inputs:
            old = previous[q.n]
            answers = spellings(context, q, raw | policies, old)
            if n != q.n or old == q.primary or answers["policy_primary"] != q.primary:
                raise ValueError("Different original choice")
            answers.update(Case.parse(q, deletion).choices(old))
            answers.update(stable(q, old, changed))
            if not header:
                header = list(answers)
                writer.writerow((*FIELDS, *header))
            if header != list(answers):
                raise ValueError("Inconsistent comparison names")
            writer.writerow((*evidence(q, source.one), *answers.values()))


class Cut(NamedTuple):
    """One opening with answers and eligibility evidence fixed before scoring."""

    number: int
    key: Evidence
    page: int
    truth: int
    replies: Replies


def read(source: Corpus) -> Iterator[Cut]:
    """Look up the page and author answer only when scoring."""
    pages = words(source.prose / source.split / "pages")
    with (source.work / "stability.tsv").open(encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter="\t")
        for row in reader:
            n = int(row["cut"])
            page = pages[bisect_right(source.first, n) - 1]
            key = tuple(int(row.pop(x)) for x in FIELDS[1:])
            del row["cut"]
            answers = {k: int(v) for k, v in row.items()}
            yield Cut(n, key, page, source.opening(n)[1], answers)


def loaded(path: Path, numbers: list[int]) -> dict[int, int]:
    """Read only requested positions from a compact ledger of first choices."""
    if not path.stat().st_size:
        return {}
    data = words(path)
    if len(data) % 7:
        raise ValueError("Partial record in strong comparison")
    if isinstance(data.obj, mmap.mmap):
        data.obj.madvise(mmap.MADV_RANDOM)
    keys = data[::7]
    result = {}
    for n in numbers:
        i = bisect_left(keys, n)
        if i < len(keys) and keys[i] == n:
            result[n] = data[7 * i + 1]
    return result


def stronger(source: Corpus, cuts: list[Cut]) -> None:
    """Apply published selections using the preferred literal reply at missing rows."""
    numbers = [c.number for c in cuts]
    literal = loaded(source.prose / "literal" / f"{source.split}.strong_next", numbers)
    others = {
        k: loaded(source.ledger / f"{source.split}.{k}", numbers)
        for k in ("rare_next", "gap_next", "next")
    }
    for n, c in zip(numbers, cuts, strict=True):
        values = c.replies
        best = literal.get(n, values["one"])
        original = values["policy_primary"]
        keep = values["keep_joint"] == original
        combined = {name: items.get(n, best) for name, items in others.items()}
        c.replies.clear()
        c.replies.update(
            literal=best,
            policy_primary=original,
            keep_joint=original if keep else best,
            **combined,
        )


def compare(scope: str, cuts: list[Cut]) -> None:
    """Compare each control with requiring agreement between the two votes."""
    results: dict[str, Comparison] = defaultdict(Comparison)
    for c in cuts:
        candidate = c.replies["keep_joint"]
        for method, y in c.replies.items():
            results[method].add(c.page, c.truth, candidate, y)
    for method, counts in results.items():
        print(
            scope,
            method,
            len(cuts),
            len({c.page for c in cuts}),
            len(counts.margins),
            *counts.values(),
        )


def matched(scope: str, cuts: list[Cut], *, literal: bool) -> None:
    """Withhold the same number of changes amongst comparable ordinary votes."""
    for method in CHECKS:
        groups: dict[Evidence, Group] = defaultdict(Group)
        for c in cuts:
            old, base = c.replies["one"], c.replies["policy_primary"]
            if c.replies[method] not in {old, base}:
                raise ValueError("The method did more than withhold")
            shift = int(c.truth == old) - int(c.truth == base)
            groups[c.key if literal else c.key[:-2]].add(
                shift, hold=c.replies[method] == old
            )
        valid = [g for g in groups.values() if 0 < g.held < g.n]
        print(
            scope,
            "plus_literal" if literal else "ordinary",
            method,
            sum(g.held for g in groups.values()),
            sum(g.observed for g in groups.values()),
            f"{fsum(g.expected() for g in groups.values()):.3f}",
            sum(g.held for g in valid),
            sum(g.observed for g in valid),
            f"{fsum(g.expected() for g in valid):.3f}",
        )


def report(source: Corpus, *, strong: bool) -> None:
    """Use one sample for every comparison including first sampled change per article."""
    cuts = list(read(source))
    if strong:
        stronger(source, cuts)
    first: dict[int, Cut] = {}
    for c in cuts:
        first.setdefault(c.page, c)
    slices = {"sample": cuts, "first": list(first.values())}
    print(
        "scope method n pages changed_pages agreement control different gain loss up down"
    )
    for name, rows in slices.items():
        compare(name, rows)
    if strong:
        return
    print(
        "scope evidence method withheld net mean variable_withheld variable_net variable_mean"
    )
    for name, rows in slices.items():
        matched(name, rows, literal=False)
        matched(name, rows, literal=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", choices=("pilot", "dev", "test"))
    parser.add_argument("action", choices=("issue", "report", "strong"))
    args = parser.parse_args()
    source = Corpus(args.dataset)
    if args.action == "issue":
        issue(source)
    else:
        report(source, strong=args.action == "strong")
