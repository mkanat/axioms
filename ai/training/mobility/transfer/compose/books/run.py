"""Prepare the blinded book review and count grammar under each edit mask."""

from __future__ import annotations

import argparse
import random
from collections import Counter
from itertools import combinations
from typing import TYPE_CHECKING

from ai.training.mobility.pg19 import PG
from ai.training.mobility.transfer.compose.books.generate import (
    HERE,
    WORK,
    Row,
    mapping,
)
from ai.training.mobility.transfer.compose.run import JOINT, SINGLES, Case, tail

if TYPE_CHECKING:
    from collections.abc import Iterator


def selected() -> list[Case]:
    """Read only the selected paragraphs, using the fixed token mapping."""
    fixed = mapping()
    cases = []
    for line in (HERE / "rows.tsv").read_text(encoding="utf-8").splitlines():
        doc, index, a, b, c, apart = line.split()
        row = Row(doc, int(index), int(a), int(b), int(c), int(apart))
        with (PG / "parts" / doc).open(encoding="utf-8") as source:
            words = next(s for no, s in enumerate(source) if no == row.line).split()
        edits = row.i, row.j, row.k
        changed = words.copy()
        for i in edits:
            changed[i] = fixed[words[i]]
        cases.append(
            Case(
                "books",
                row.line,
                doc,
                edits,
                words,
                changed,
                (True,) * 3,
                tuple(bool(row.apart & (1 << i)) for i in range(3)),
            )
        )
    if len({c.doc for c in cases}) != len(cases):
        raise ValueError("Duplicate book")
    return cases


def packs(sample: list[Case]) -> Iterator[tuple[str, list[tuple[Case, int]]]]:
    """Distribute the variants of each title across separate pairs of readers."""
    rng = random.Random(20270105)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - Repeatable blinding.
    for start in range(0, len(sample), 150):
        ballots: list[list[tuple[Case, int]]] = [[] for _ in range(7)]
        for c in sample[start : start + 150]:
            for ballot, m in zip(ballots, rng.sample(range(1, 8), 7), strict=True):
                ballot.append((c, m))
        for name, b in zip("abcdefg", ballots, strict=True):
            rng.shuffle(b)
            yield f"{start // 150 + 1}{name}", b


def prepare(sample: list[Case]) -> None:
    """Regenerate reader packs from the saved book coordinates."""
    WORK.mkdir(parents=True, exist_ok=True)
    seen: set[str] = set()
    ids: dict[tuple[str, int], str] = {}
    for name, pack in packs(sample):
        lines = []
        for i, (case, m) in enumerate(pack, 1):
            text = case.sentence(m)
            if text in seen:
                raise ValueError("Duplicate output")
            seen.add(text)
            ids[(case.doc, m)] = f"{name}{i:03}"
            lines.append(f"{i:03} {text}\n")
        (WORK / f"{name}.txt").write_text("".join(lines), encoding="utf-8")

    with (WORK / "manifest.tsv").open("w", encoding="utf-8") as out:
        for c in sample:
            print(
                c.doc,
                c.number,
                *(ids[(c.doc, m)] for m in (*SINGLES, *JOINT)),
                file=out,
                sep="\t",
            )


def planning(n: int) -> None:
    """Independent-binomial sensitivity calculation, separate from census results."""
    lo = max(k for k in range(n // 20) if tail(n, k, 0.05) <= 0.025)
    hi = next(k for k in range(n // 20, n) if 1 - tail(n, k - 1, 0.05) <= 0.025)
    print(
        "Cases / low / high / power at 1% and 10%",
        n,
        lo,
        hi,
        tail(n, lo, 0.01),
        1 - tail(n, hi - 1, 0.10),
    )


def decisions(
    sample: list[Case],
) -> tuple[dict[str, dict[int, str]], dict[str, set[int]]]:
    """Map both readers and every necessary review to a book and an edit mask."""
    keys = {
        f"{name}{i:03}": (c.doc, m)
        for name, pack in packs(sample)
        for i, (c, m) in enumerate(pack, 1)
    }
    scores: dict[str, dict[int, str]] = {c.doc: {} for c in sample}
    agreed: dict[str, set[int]] = {c.doc: set() for c in sample}
    votes = Counter()
    for line in (HERE / "votes.tsv").read_text(encoding="utf-8").splitlines():
        key, x, y, *extra = line.split("\t")
        doc, m = keys.pop(key)
        votes[x + y] += 1
        if x == y != "U":
            if extra:
                raise ValueError("Unneeded review")
            score = x
            agreed[doc].add(m)
        else:
            score, _ = extra
        if not {x, y, score} <= {"P", "F", "U"}:
            raise ValueError("Bad vote")
        scores[doc][m] = score
    if keys:
        raise ValueError("Missing votes")
    print("Paired votes", votes)
    return scores, agreed


def outcome(status: dict[int, str]) -> str:
    """Require all three singles and distinguish an unresolved combination."""
    if not all(status[m] == "P" for m in SINGLES):
        return "outside"
    combined = {status[m] for m in JOINT}
    if "F" in combined:
        return "failure"
    return "uncertain" if "U" in combined else "success"


def report(sample: list[Case]) -> None:
    """Count every edit and compare joint decisions on the original title base."""
    scores, agreed = decisions(sample)
    total = Counter()
    conditional = Counter()
    predictions = Counter()
    novelty = Counter()
    for c in sample:
        status = scores[c.doc]
        for m, label in status.items():
            total[(m.bit_count(), label)] += 1
        for m in JOINT:
            allow = all(status[k] == "P" for k in SINGLES if k & m)
            predictions[(allow, status[m])] += 1
        result = outcome(status)
        if result != "outside":
            conditional[("all", result)] += 1
            conditional[("pattern", "".join(status[m] for m in JOINT))] += 1
            if len(agreed[c.doc]) == 7:
                conditional[("unanimous", result)] += 1
            if all(k in agreed[c.doc] for k in SINGLES):
                rejected = any(m in agreed[c.doc] and status[m] == "F" for m in JOINT)
                conditional[
                    ("singles agree", "both reject" if rejected else "other")
                ] += 1
            for m, apart in zip(JOINT[:-1], c.apart, strict=True):
                novelty[(apart, status[m])] += 1
    print("Exact originals", len(sample), "alternatives", total)
    print("Predicted / observed", predictions)
    for group in (SINGLES, JOINT[:-1], (*SINGLES, *JOINT[:-1])):
        print(
            "Triple vs all pass for masks",
            group,
            Counter(
                (all(status[m] == "P" for m in group), status[7])
                for status in scores.values()
            ),
        )
    print(
        "Triple vs any failed single",
        Counter(
            (any(status[m] == "F" for m in SINGLES), status[7])
            for status in scores.values()
        ),
    )
    print(
        "Doubles never seen together",
        Counter(
            scores[c.doc][m]
            for c in sample
            for m, apart in zip(JOINT[:-1], c.apart, strict=True)
            if apart
        ),
    )
    print("All singles passing", conditional)
    print("Double edits by novelty when singles pass", novelty)
    print(
        "Operational triples, decisive agreement",
        Counter(scores[c.doc][7] for c in sample if 7 in agreed[c.doc]),
    )
    print(
        "Failures after all singles pass",
        [c.doc for c in sample if outcome(scores[c.doc]) == "failure"],
    )


def coverage(sample: list[Case]) -> None:
    """Count distinct changes and signed obligations across the panel."""
    edits = {(c.original[i], c.changed[i]) for c in sample for i in c.edits}
    pairs = {tuple(sorted(p)) for p in edits}
    requirements = {
        (c.changed[a], c.changed[b], b - a)
        for c in sample
        for a, b in combinations(c.edits, 2)
    }
    print(
        "Directions / word pairs / distinct signed obligations",
        len(edits),
        len(pairs),
        len(requirements),
    )
    print("Entirely novel pairs", sum(sum(c.apart) for c in sample))


def main() -> None:
    """Print sensitivity planning and regenerate or score the packets."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepare", action="store_true")
    args = parser.parse_args()
    sample = selected()
    coverage(sample)
    planning(len(sample))
    planning(320)
    if args.prepare:
        prepare(sample)
    else:
        report(sample)


if __name__ == "__main__":
    main()
