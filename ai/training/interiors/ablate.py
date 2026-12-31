"""Trace what happened to a changed word, then withhold its observations."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.beyond.run import Writer
from ai.training.interiors.run import (
    OUT,
    Topic,
    align,
    intervals,
    novel,
    sources,
    topic,
)
from ai.training.interiors.similar import (
    BUDGET,
    Columns,
    Opening,
    choose,
    shortlist,
    supported,
)
from ai.training.interiors.study import Output, prompts, read

if TYPE_CHECKING:
    from ai.training.interiors.run import Change


def check(w: Writer, cols: Columns, i: int, panel: list[str]) -> Counter[str]:
    """Keep the visible prompt and the blocked words, change the cue evidence."""
    result: Counter[str] = Counter()
    table = w.table
    p = table.encode(panel[i].split())
    q = table.encode(panel[i ^ 1].split())
    (x,) = set(p).difference(q)
    signal = topic(w, p, BUDGET)
    if x not in signal.cues:
        return result
    result["selected"] += 1
    original = read(i, panel[i]).get("both")
    base = Opening(p, align(sources(w, p, BUDGET), 1024))
    abbreviated = topic(w, [y for y in signal.cues if y != x], BUDGET)
    # Only changed words outside the visible prompt are eligible in either arm.
    unseen = Topic(signal.cues, abbreviated.rows, abbreviated.relative)
    off = choose(w, cols, base, unseen, displaced=True).get("both")
    revised = None if off is None else Output.changed(w, off)
    changed = original is not None and (
        revised is None or original.body != revised.body
    )
    result["removed_changed"] += changed
    if changed:
        result["removed_lost"] += revised is None
        result["removed_changed_source"] += (
            revised is not None
            and original is not None
            and revised.first != original.first
        )
    other = read(i ^ 1, panel[i ^ 1]).get("both")
    result["removed_matches_other"] += (
        changed
        and revised is not None
        and other is not None
        and revised.body == other.body
    )
    if original is not None:
        result["chosen"] += table.text[original.cue] == x
        result["chosen_and_altered"] += changed and table.text[original.cue] == x
    result.update(access(w, cols, base, signal, x))
    return result


def access(
    w: Writer, cols: Columns, base: Opening, signal: Topic, x: int
) -> Counter[str]:
    """Trace availability through each stage of the primary selection."""
    result: Counter[str] = Counter()
    table = w.table
    only = Topic(
        signal.cues, [r for r in signal.rows if table.text[r.at] == x], signal.relative
    )
    blocked = set(signal.cues).union(base.prompt)
    result["any_candidate"] += any(
        blocked.isdisjoint(c.replaced) and set(signal.cues).isdisjoint(c.source.words)
        for c in intervals(table, base.ends, only)
    )
    head = shortlist(w, cols, base, signal, displaced=True)["both"]
    allowed = [c for _, c in sorted(head, reverse=True) if table.text[c.cue] == x]
    result["shortlisted"] += bool(allowed)
    winner: Change | None = None
    for c in allowed:
        if supported(table, c) and novel(table, c.body()):
            winner = c
            break
    result["possible"] += winner is not None
    return result


def batch(part: int, step: int) -> None:
    """Score a disjoint set of openings."""
    w = Writer.open()
    cols = Columns()
    panel = prompts()
    for i in range(part, len(panel), step):
        counts = check(w, cols, i, panel)
        (OUT / f"ablate-{i:02d}.json").write_text(
            json.dumps(counts) + "\n", encoding="utf-8"
        )
        print(i, flush=True)


def report() -> None:
    """Sum counts across eligible openings."""
    total: Counter[str] = Counter()
    for i in range(len(prompts())):
        counts = json.loads((OUT / f"ablate-{i:02d}.json").read_text(encoding="utf-8"))
        total.update(counts)
    print(dict(total))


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
