"""Inspect what the writers actually do after appending their own predictions."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from itertools import groupby
from typing import TYPE_CHECKING

from ai.training.recurrence.ledger import SOURCE
from ai.training.recurrence.reopen.chain import NAMES, pages
from ai.training.recurrence.reopen.report import HERE
from ai.training.recurrence.reopen.verify import BUDGET, panels, trails, visible_vocab

if TYPE_CHECKING:
    from ai.training.recurrence.ledger import Seq
    from ai.training.recurrence.reopen.chain import Entry
    from ai.training.recurrence.reopen.verify import Decision, Trail


def state(arm: int, d: Decision) -> tuple[Seq, ...]:
    """Retain enough of the current input to determine every future decision."""
    p = d.visible
    end = p[-d.width :] if d.width else ()
    if arm in {0, 2}:
        return (end,)
    if arm in {1, 3}:
        # Once two disjoint flanks always fit, the middle cannot affect the frame.
        if len(p) < 5 + 12 + 12:
            return (p,)
        return p[:17], p[-12:], end
    raise ValueError("Nearest uses interior positions")


def loop(t: Trail) -> tuple[int, int] | None:
    """Give the first certified cycle's start and length in generated positions."""
    seen: dict[tuple[Seq, ...], int] = {}
    start = len(t.steps[0].visible)
    for d in t.steps:
        key = state(t.arm, d)
        here = len(d.visible) - start
        if key in seen:
            before = seen[key]
            out = t.written
            if (
                len(out) != BUDGET
                or 0 in out
                or out[before : before + len(out) - here] != out[here:]
            ):
                raise ValueError("Contradicted recurrence")
            return before, here - before
        seen[key] = here
    return None


def repeating(out: Seq) -> bool:
    """Test for a repeated tail with at least three copies and twelve tokens."""
    if len(out) != BUDGET or 0 in out:
        return False
    for period in range(1, 13):
        copies = max(3, (12 + period - 1) // period)
        if out[-period * copies :] == out[-period:] * copies:
            return True
    return False


def count(
    c: Counter[str], t: Trail, full: Seq, page: list[Entry], first_new: int
) -> None:
    """Check the exact-length shortcut up to the first disagreement at every call."""
    out = t.written
    q = len(t.steps[0].visible)
    if full[:q] != t.steps[0].visible:
        raise ValueError("Different opening")
    answer = full[q:]
    correct = 0
    for x, y in zip(out, answer, strict=False):
        if x != y:
            break
        correct += 1
    copied = []
    for j, d in enumerate(t.steps):
        at = len(d.visible) - q
        if at <= correct:
            expected = page[q + at - 1].matched[t.arm]
            if (
                full[: q + at] != d.visible
                or min(BUDGET - at, expected) != correct - at
            ):
                raise ValueError("Chaining disagrees with direct generation")
        else:
            c["after_error"] += 1
        if d.offset < len(d.reply):
            copied.append(j)
    c["prompts"] += 1
    c["calls"] += len(t.steps)
    c["copied"] += bool(copied)
    c["copied_later"] += any(copied)
    c["copied_twice"] += len(copied) > 1
    termination(c, t, answer, first_new)


def termination(c: Counter[str], t: Trail, answer: Seq, first_new: int) -> None:
    """Separate proper endings, unanswered continuations and repeated states."""
    out = t.written
    c["can_end"] += len(answer) <= BUDGET
    c["can_end_6"] += 6 < len(answer) <= BUDGET
    if not t.steps[-1].reply:
        c["abstain"] += 1
        if len(t.steps) > 1:
            c["later_abstain"] += 1
            c["unseen"] += t.steps[-1].visible[-1] >= first_new
    elif out[-1] == 0:
        c["end"] += 1
        c["early"] += len(out) < len(answer)
        c["on_time"] += len(out) == len(answer)
        c["exact"] += out == answer
        c["exact_6"] += len(answer) > 6 and out == answer
    else:
        c["limit"] += 1
    c["tail"] += repeating(out)
    if t.arm < 4:
        c["loop"] += loop(t) is not None


def run(split: str) -> None:
    """Keep one page per trial and score the two disjoint samples separately."""
    v = visible_vocab(split)
    labels = panels(split)
    counts: dict[tuple[str, int], Counter[str]] = defaultdict(Counter)
    issued = groupby(trails(split), key=lambda t: t.row)
    with (SOURCE / f"{split}.txt").open(encoding="utf-8") as source:
        for page, line in zip(pages(split), source, strict=True):
            r = page[0].row
            if r not in labels:
                continue
            row, g = next(issued)
            full = (*v.encode(line), 0)
            for i, t in zip(range(len(NAMES)), g, strict=True):
                if r != row or t.arm != i:
                    raise ValueError("Different assignment")
                if labels[r] == "gate" and not page[len(t.steps[0].visible) - 1].used:
                    raise ValueError("Selected start has no return")
                count(counts[(labels[r], i)], t, full, page, v.first_new)
    if next(issued, None):
        raise ValueError("Extra prompt")
    fields = [
        "prompts",
        "calls",
        "after_error",
        "copied",
        "copied_later",
        "copied_twice",
        "end",
        "early",
        "on_time",
        "exact",
        "can_end",
        "exact_6",
        "can_end_6",
        "abstain",
        "later_abstain",
        "unseen",
        "limit",
        "tail",
        "loop",
    ]
    with (HERE / f"{split}.roll.tsv").open("w", encoding="ascii") as f:
        print("panel", "writer", *fields, sep="\t", file=f)
        for (label, i), c in sorted(counts.items()):
            print(
                label,
                NAMES[i],
                *(c[k] if k != "loop" or i < 4 else "NA" for k in fields),
                sep="\t",
                file=f,
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    run(parser.parse_args().split)
