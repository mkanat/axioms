"""Check supporting articles on a separate replay and reconcile all main comparisons."""

from __future__ import annotations

import argparse
from collections import defaultdict
from hashlib import sha256
from heapq import nsmallest

from ai.training.revisions.meaning.positions import DATA
from ai.training.revisions.meaning.verify import replay
from ai.training.revisions.meaning.witnesses.record import DIR, claims

GROUPS = {
    "all": "all",
    "fresh": "new_neighbors",
    "recent": "later_clear",
    "strict": "strict",
    "collection": "collection",
}


def repeat(split: str) -> int:
    """Reuse the separate writer reconstruction to remeasure up to 512 disagreements."""
    rows = list(claims(split))
    chosen = nsmallest(
        512,
        (i for i, c in enumerate(rows) if c.common != c.ranked),
        key=lambda i: sha256(f"audit/{i}".encode("ascii")).digest(),
    )
    work: dict[int, list[int]] = defaultdict(list)
    for i in chosen:
        work[rows[i].x].append(i)
    edits = replay.select(DATA / "train" / "edits", replay.EDIT, set(work))
    with (DATA / split / "questions").open(encoding="ascii") as f:
        questions = [tuple(map(int, line.split())) for line in f]
    for word, indices in work.items():
        pool = replay.partners(word, edits[word], bytearray())
        for i in indices:
            frame = questions[i][1:]
            row = rows[i]
            actual = []
            for y in (row.ranked, row.common):
                hits = [replay.match(frame, e) for e in pool.direct[y]]
                support = replay.Support(hits)
                exteriors = {
                    h.event.sides for h in hits if h.counts[0] == support.full[0]
                }
                actual.extend((*support.full, int(len(exteriors) > 1)))
            if tuple(actual) != row[5:]:
                raise ValueError("Supporting articles disagree")
    return len(chosen)


def totals(split: str) -> int:
    """Check all common, ranked and near answers against the original scoring program."""
    source: dict[tuple[str, str], list[int]] = {}
    with (DATA / split / "writing.txt").open(encoding="ascii") as f:
        next(f)
        for row in f:
            group, method, _, *values = row.split()
            source[(group, method)] = list(map(int, values))
    n = 0
    with (DIR / f"{split}.txt").open(encoding="ascii") as f:
        next(f)
        for row in f:
            group, matches, pages, *values = row.split()
            if group == "group":
                break
            if group in GROUPS and matches == "all" and pages == "all":
                base = source[(GROUPS[group], "ranked")]
                result = list(map(int, values))
                if result[6:9] + result[10:15] != base[7:12] + base[13:15] + [base[12]]:
                    raise ValueError("Primary disagreement counts differ")
                n += 1
        for row in f:
            group, method, *values = row.split()
            if group == "draw":
                break
            base = source[(GROUPS[group], method)]
            result = list(map(int, values))
            if result[:4] != base[:4] or result[5] != base[6]:
                raise ValueError("Secondary denominator or comparison counts differ")
            n += 1
    if n != 4 * len(GROUPS):
        raise ValueError("Incomplete comparison check")
    return n


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    arg = parser.parse_args()
    print(arg.split, repeat(arg.split), "reconstructed disagreements")
    print(arg.split, totals(arg.split), "reconciled groups")
