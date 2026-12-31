"""Independently resolve the recorded disputes on the original training observations."""

from __future__ import annotations

import argparse
import itertools
from array import array
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.prose.literal.audit import binary
from ai.training.recurrence.interior.audit import compare, donor, keep, leading, vote
from ai.training.recurrence.interior.clues.elect import RULES, openings, post
from ai.training.recurrence.interior.clues.write import ballots
from ai.training.recurrence.interior.request import KINDS
from ai.training.recurrence.ledger import SOURCE
from ai.training.recurrence.structure.collect import Sites

if TYPE_CHECKING:
    from ai.training.recurrence.interior.audit import Donor
    from ai.training.recurrence.interior.clues.write import Ballot
    from ai.training.recurrence.interior.origins import Election
    from ai.training.recurrence.ledger import Seq


def agreement(x: Seq, y: Seq, h: int) -> tuple[int, int]:
    """Translate the candidate to every possible source in the visible interval."""
    longest = total = 0
    for j, mass in enumerate(x):
        if mass != y[h]:
            continue
        same = {
            k for k, t in enumerate(y) if 0 <= k + j - h < len(x) and t == x[k + j - h]
        }
        total = max(total, len(same))
        a = b = h
        while a - 1 in same:
            a -= 1
        while b + 1 in same:
            b += 1
        longest = max(longest, b - a + 1)
    return total, longest


def primary(x: Seq, rest: Seq, y: Seq, h: int, f: array[int]) -> dict[str, Seq]:
    """Score the before-and-after controls without consulting candidate addresses."""
    here = y[h] in x
    there = y[h] in rest
    a, b = agreement(x, y, h)
    c, d = agreement(x[::-1], y, h)
    return {
        "tie": (),
        "cue": (int(here),),
        "rare": (int(here and f[y[h]] < 100000),),
        "inside": (int(here and not there),),
        "outside": (int(there),),
        "whole": (int(there or here),),
        "after": (int(len(y) > h + 1 and y[h + 1] in x),),
        "mass": (sum(min(x.count(i), y.count(i)) for i in set(y)) if here else 0,),
        "signed": (a,),
        "reverse": (c,),
        "run": (b,),
        "back": (d,),
        "top": (int(f[y[h]] == f[0]),),
        "frequent": (f[y[h]],),
    }


def priorities(
    e: Election, all_votes: list[Donor], heads: list[Donor], h: int, f: array[int]
) -> dict[int, dict[str, Seq]]:
    """Record one vote per training site after a direct positional comparison."""
    q, d, _ = e
    a, z = int(d["a"]), int(d["z"])
    x = q.visible[q.width + a : -z]
    rest = q.visible[: q.width + a] + q.visible[-z:]
    support = {n: Counter(y.answer[:n] for y in all_votes) for n in range(1, 6)}
    values = {}
    for row in heads:
        score = primary(x, rest, row.answer, h, f)
        col = tuple(support[n][row.answer[:n]] for n in range(1, 6))
        score["column"] = col
        score["column_top"] = col + score["top"]
        score["column_frequent"] = col + score["frequent"]
        score["column_first"] = col + score["cue"]
        score["cue_first"] = score["cue"] + col
        inner = compare(x, row.p[a:-z])
        values[row.site] = {k: (*s, *inner) for k, s in score.items()}
    return values


def check(s: Sites, e: Election, f: array[int], b: Ballot | None) -> int:
    """Compare eligibility and every site with the independent vote."""
    q = e.q
    all_votes = [donor(s, q, i) for i in e.ids]
    heads = leading(all_votes)
    h = next(
        i
        for i, c in enumerate(zip(*(r.answer for r in heads), strict=False))
        if len(set(c)) > 1
    )
    if any(r.answer[h] <= 0 for r in heads):
        if b is not None:
            raise ValueError("Unexpected intervention")
        return 0
    if b is None or h != b.fields[4]:
        raise ValueError("Missing intervention")
    scores = priorities(e, all_votes, heads, h, f)
    for k, i in zip(RULES, b.ids, strict=True):
        chosen = vote(keep(heads, {j: values[k] for j, values in scores.items()})).first
        answer = next(r.answer for r in heads if r.site == chosen)
        words = tuple(t if t >= 0 else q.visible[-1 - t] for t in answer)
        if i != chosen or words != b.output[k]:
            raise ValueError((q.number, k, "Wrong selection"))
    return len(heads)


def audit(s: Sites, split: str, kind: str) -> None:
    """Take every 137th tie before applying any condition on the disputed word."""
    c = binary(SOURCE / "index" / "counts")
    f = array("I", (b - a for a, b in itertools.pairwise(c)))
    f[0] = max(f[1:])
    rows = ballots(split, kind)
    b = next(rows, None)
    sampled = active = sites = 0
    stream = openings(s, split) if kind == "prefix" else post(s, split, kind)
    for n, e in enumerate(stream):
        available = b is not None and b.fields[0] == e.q.number
        if n % 137 == 0:
            sampled += 1
            active += available
            sites += check(s, e, f, b if available else None)
        if available:
            b = next(rows, None)
    if b is not None:
        raise ValueError("Unexpected ballots")
    print(
        split,
        kind,
        sampled,
        "ties",
        active,
        "active",
        sites,
        "leading sites",
        active * len(RULES),
        "selections",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    args = parser.parse_args()
    source = Sites()
    for name in KINDS:
        audit(source, args.split, name)
