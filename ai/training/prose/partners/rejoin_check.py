"""Recover the construction decisions independently from the training index."""

from __future__ import annotations

import argparse
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.prose.partners.reader import Reader, vote
from ai.training.prose.partners.records import panels, rules
from ai.training.prose.partners.rejoin import Proposal, arms, replies

if TYPE_CHECKING:
    from collections.abc import Sequence
    from pathlib import Path

    from ai.training.prose.literal.audit import Words


def possible(reader: Reader, x: int) -> list[Words]:
    """Reconstruct up to seven positions after every x in order of occurrence."""
    lo, hi = reader.counts[x : x + 2]
    rows = []
    for pos in sorted(reader.positions[lo:hi]):
        w = tuple(reader.text[pos + 1 : pos + 8])
        if 0 in w:
            w = w[: w.index(0)]
        rows.append((*w, *(0,) * (7 - len(w))))
    return rows


def continued(plan: Words, rows: Sequence[Words], rule: str) -> Proposal:
    """Use the specified shared positions and a different immediate follower."""
    n = 2 if rule == "early" else 3
    if not plan[n - 1]:
        return Proposal(plan, 0)
    offset = int(rule == "late")
    shared = [2] if rule == "last" else list(range(1, n))
    options = [
        plan[:n] + w[n + offset : 6 + offset]
        for w in rows
        if w[0] != plan[0] and all(w[i + offset] == plan[i] for i in shared)
    ]
    return Proposal(vote(options, None) if options else plan, len(options))


def assembled(donors: Sequence[Words], rows: Sequence[Words], rule: str) -> Proposal:
    """Write a sequence from the participating donors and extra observations."""
    text: list[int] = []
    active = 0
    for k in range(6):
        anchor = max(0, k - (2 if rule == "two" else 1))
        if rule in {"strict", "original"}:
            anchor = 0
        prior = tuple(text)
        sites = [d for d in donors if d[anchor:k] == prior[anchor:]]
        votes = Counter(d[k] for d in sites)
        if rule in {"one", "two", "original"}:
            active += any(d[:k] != prior for d in sites)
        elif k:
            j = k + int(rule == "shift")
            direct = Counter(
                w[j]
                for w in rows
                if w[j - 1] and (rule == "column" or w[j - 1] == text[-1])
            )
            if direct.keys() & votes.keys():
                active += 1
                for token in votes:
                    votes[token] *= direct[token]
        token, _ = votes.most_common(1)[0]
        text.append(token)
        if not token:
            return Proposal(tuple(text) + (0,) * (6 - len(text)), active)
    return Proposal(tuple(text), active)


def run(base: Path, split: str, stride: int) -> None:
    """Sample arms in their original order and check all decisions on each."""
    work = base / "prose" / "partners"
    reader = Reader(base)
    names = rules(work)
    stream = replies(work / f"{split}.rejoin")
    index = checked = 0
    for p in panels(work, split):
        for arm, name in arms(p):
            number, group, proposals = next(stream)
            if (number, group) != (p.number, arm):
                raise ValueError("Unexpected arm")
            index += 1
            if (index - 1) % stride:
                continue
            bit = 1 << names.index(name)
            donors = [
                d.words
                for d, mask in zip(p.donors, p.members, strict=True)
                if mask & bit
            ]
            rows = possible(reader, p.x)
            for mode, actual in proposals.items():
                if mode in {"bridge", "last", "late", "early"}:
                    expected = continued(p.choice(name), rows, mode)
                else:
                    expected = assembled(donors, rows, mode)
                if actual != expected:
                    raise ValueError(f"Mismatch on cut {p.number}, {arm} {mode}")
                checked += 1
    if next(stream, None) is not None:
        raise ValueError("Unexpected extra ballots")
    print(f"Verified {checked} sampled decisions across {index} starting ballots")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--stride", type=int)
    args = parser.parse_args()
    run(
        ROOT / "prose" / "pilot" if args.pilot else ROOT,
        args.split,
        args.stride or (1 if args.pilot else 512),
    )
