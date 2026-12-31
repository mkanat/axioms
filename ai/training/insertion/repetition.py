"""Check sensitivity to other book IDs carrying the same surrounding passage."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.beyond.run import Writer, occurrences
from ai.training.completion.evaluate import key
from ai.training.insertion.audit import check
from ai.training.insertion.bases import cues
from ai.training.insertion.report import decisions
from ai.training.insertion.run import Search
from ai.training.insertion.study import OUT, trials

if TYPE_CHECKING:
    from ai.training.completion.index import Index
    from ai.training.insertion.bases import Base, Words
    from ai.training.insertion.run import Trace

WIDTH = 24


def shared(t: Index, a: int, b: int) -> bool:
    """Test for an aligned run of 24 or more tokens about a common occurrence."""
    if not t.text[a] or t.text[a] != t.text[b]:
        return False
    total = 1
    for d in (-1, 1):
        i, j = a + d, b + d
        while t.text[i] and t.text[i] == t.text[j]:
            total += 1
            if total >= WIDTH:
                return True
            i += d
            j += d
    return False


def alternative(w: Writer, b: Base) -> int:
    """Look for at least one recurrence without as long an exact match."""
    for site in occurrences(w.table, (*b.body, w.period)):
        if w.book(site) != b.book and not shared(w.table, site, b.pos + 1):
            return site
    return -1


def evaluate(
    w: Writer, prompt: Words, a: Trace | None
) -> tuple[Trace | None, list[int]]:
    """Remove the recurrence bonus if even the other books repeat this passage."""
    search = Search(w, prompt)
    origins = cues(w.table, prompt)
    evidence = search.scorer.evidence(origins)
    chosen = search.scorer.ordered(origins, evidence, positioned=True)
    if a and chosen[a.depth - 1].base.pos != a.source:
        raise ValueError("Different original ranking")
    for item in chosen:
        b = item.base
        if item.repeated >= 0 and shared(w.table, item.repeated, b.pos + 1):
            search.scorer.repetitions[b.body] = alternative(w, b)
    updated = search.scorer.ordered(origins, evidence, positioned=True)
    new = search.construct(updated, "inside").get("inside")
    if new:
        check(w, prompt, prompt, new, "inside")
    if not a:
        return new, []
    first = a.repeated >= 0 and shared(w.table, a.repeated, a.source + 1)
    removed = first and search.scorer.repetitions[chosen[a.depth - 1].base.body] < 0
    same = new is not None and a.ending == new.ending
    repeated_cue = shared(w.table, a.first, a.second)
    return new, [int(v) for v in (first, removed, same, repeated_cue)]


def batch(part: int, step: int) -> None:
    """Reapply the same rule, dropping just recurrence bonuses explained by reuse."""
    w = Writer.open()
    for i, (p, records) in enumerate(trials()):
        if i % step != part:
            continue
        new, bits = evaluate(w, tuple(w.table.encode(p.split())), records.get("inside"))
        data = {"prompt": key(p), "traces": new, "flags": bits}
        (OUT / f"repeat-{i:02d}.json").write_text(
            json.dumps(data, sort_keys=True) + "\n", encoding="utf-8"
        )
        print(i, *bits, flush=True)


def report() -> None:
    """Count the original outputs that survive this one change, without regrading."""
    readers = decisions()
    counts: Counter[str] = Counter()
    rows = trials()
    for i, (p, records) in enumerate(rows):
        if "inside" not in records:
            continue
        a = records["inside"]
        row = json.loads((OUT / f"repeat-{i:02d}.json").read_text(encoding="utf-8"))
        bits = row["flags"]
        if row["prompt"] != key(p):
            raise ValueError("Changed output")
        group = rows[i - i % 2], rows[i - i % 2 + 1]
        grades = readers.evaluate(group, "inside", i % 2)
        first, removed, same, duplicate = map(int, bits)
        counts["answers"] += 1
        counts["same_passage"] += first
        counts["bonus_removed"] += removed
        counts["same_output"] += same
        counts["same_cue_passage"] += duplicate
        counts["same_strict"] += same and "strict" in grades
        counts["same_checked"] += same and "checked" in grades
        if "checked" in grades:
            print(i, first, removed, same, duplicate, a.ending)
    print(dict(counts))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--part", type=int, default=0)
    parser.add_argument("--step", type=int, default=1)
    parser.add_argument("--report", action="store_true")
    args = parser.parse_args()
    if args.report:
        report()
    else:
        batch(args.part, args.step)
