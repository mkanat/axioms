"""Charge each rule for its entire answer, including any mistakes after a change."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.prose.free.echo.alternatives import ORIGINAL, POLICIES, REPEATS
from ai.training.prose.free.echo.witness import repeats
from ai.training.prose.free.metrics import (
    LIMIT,
    cycle,
    measure,
    prefix,
    reference,
    repeated,
)
from ai.training.prose.free.sample import GROUPS, read
from ai.training.prose.free.score import Score, check, load, paired, write
from ai.training.prose.run import home

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.free.metrics import (
        Result,
    )
    from ai.training.prose.free.sample import Opening
    from ai.training.prose.free.score import Panels, Tally
    from ai.training.prose.live.names import Words


PAIRS = (
    *((tag, ORIGINAL) for tag in POLICIES if tag != ORIGINAL),
    *(("signed", tag) for tag in REPEATS if tag != "signed"),
    *(("observed", tag) for tag in ("copied", "moved", "origin", "signed")),
)


def references(s: Score, q: Opening) -> tuple[Result, set[Words], Words]:
    """Use the same End convention and original article as in free.score."""
    r = q.row
    cut = s.starts[r] + q.cut
    goal = reference(tuple(s.words[cut : min(cut + LIMIT, s.starts[r + 1] - 1)]))
    prompt = tuple(s.words[s.starts[r] : cut])
    seen: set[Words] = set()
    while r >= 0 and s.pages[r] == q.page:
        row = (
            prompt if r == q.row else tuple(s.words[s.starts[r] : s.starts[r + 1] - 1])
        )
        seen.update(row[i : i + 6] for i in range(len(row) - 5))
        r -= 1
    return goal, seen, prompt[-6:]


def compare(a: Result, b: Result, goal: Result) -> Tally:
    """Hold output length equal and assess the first block where the two differ."""
    common = min(len(a.words), len(b.words))
    left = a.words[:common]
    right = b.words[:common]
    cap = common == LIMIT
    p = prefix(a.through, b.through)
    k = p - p % 6
    change = a != b
    on = change and goal.through[:k] == a.through[:k]
    available = on and len(goal.words) >= k + 6
    target = goal.through[k : k + 6]
    new = a.through[k : k + 6]
    old = b.through[k : k + 6]
    return Counter(
        {
            "common_six": int(common >= 7),
            "common_repeat_lost": int(repeated(right) and not repeated(left)),
            "common_repeat_added": int(repeated(left) and not repeated(right)),
            "common_author_repeat": int(repeated(goal.words[:common])),
            "wrong_before_change": int(change and not on),
            "before_new_at_change": int(change and any(repeats(b.words[: k + 6], k))),
            "after_new_at_change": int(change and any(repeats(a.words[: k + 6], k))),
            "before_right_new_next": int(
                on and old[:1] == target[:1] and any(repeats(b.words[: k + 6], k))
            ),
            "after_right_new_next": int(
                on and new[:1] == target[:1] and any(repeats(a.words[: k + 6], k))
            ),
            "before_repeat": int(repeated(right)),
            "after_repeat": int(repeated(left)),
            "before_cycle": int(bool(cycle(right))),
            "after_cycle": int(bool(cycle(left))),
            "both_cap": int(cap),
            "before_cap_repeat": int(cap and repeated(right)),
            "after_cap_repeat": int(cap and repeated(left)),
            "first_change_on_path": int(on),
            "on_path_six_real": int(available),
            "whole_first_before": int(on and old == target),
            "whole_first_after": int(on and new == target),
            "six_first_before": int(available and old == target),
            "six_first_after": int(available and new == target),
            "correct_at_split_before": int(on and old[:1] == target[:1]),
            "correct_at_split_after": int(on and new[:1] == target[:1]),
            "kept_prefix": int(change and p > k),
            "lost_exact_repeat": int(
                on and old == target and any(repeats(b.words[: k + 6], k))
            ),
            "added_exact_repeat": int(
                on and new == target and any(repeats(a.words[: k + 6], k))
            ),
        }
    )


type Events = dict[tuple[int, str], list[dict[str, str]]]


def declines(folder: Path) -> Events:
    """Read ordered changes including steps where no alternative was possible."""
    events: Events = defaultdict(list)
    with (folder / "declines.tsv").open(encoding="ascii") as f:
        for e in csv.DictReader(f, delimiter="\t"):
            q = int(e["n"]), e["tag"]
            if events[q] and int(events[q][-1]["offset"]) >= int(e["offset"]):
                raise ValueError((q, "Reordered event"))
            events[q].append(e)
    return events


def first(
    entries: list[dict[str, str]], after: Result, before: Result, goal: Result
) -> Tally:
    """Inspect the ordinary choice before the very first intervention on this path."""
    k = int(entries[0]["offset"]) if entries else LIMIT
    prior = before.through
    changed = before != after
    if changed and not entries:
        raise ValueError("Unexplained change")
    if entries:
        prior_step = tuple(map(int, entries[0]["before"].split()))
        if prior_step != prior[k : k + 6] or after.through[:k] != prior[:k]:
            raise ValueError("First veto at another opening")
    on = bool(entries and prior[:k] == goal.through[:k])
    whole = on and prior[k : k + 6] == goal.through[k : k + 6]
    real = on and len(goal.words) >= k + 6
    total = sum(int(e["changed"]) for e in entries)
    if bool(total) != changed:
        raise ValueError("Different path with identical words")
    return Counter(
        {
            "drafts": 1,
            "affected": int(bool(entries)),
            "changed": int(changed),
            "first_rejected_on_path": int(on),
            "real_chances": int(real),
            "first_rejected_correct": int(whole),
            "real_correct": int(whole and real),
            "first_rejection_retained": int(
                bool(entries) and entries[0]["retained"] == "1"
            ),
            "first_rejection_replaced": int(
                bool(entries) and entries[0]["changed"] == "1"
            ),
            "correct_replaced": int(whole and entries[0]["changed"] == "1"),
            "steps_affected": len(entries),
            "steps_retained": sum(int(e["retained"]) for e in entries),
            "steps_changed": total,
            "offers_rejected": sum(int(e["rejected"]) for e in entries),
        }
    )


def outcomes(folder: Path) -> Iterator[tuple[Opening, dict[str, Result]]]:
    """Validate every issued file and check the shared opening."""
    check(folder)
    streams = {k: load(folder, k) for k in POLICIES}
    for q in read(folder / "openings.tsv"):
        drafts = {}
        for tag, it in streams.items():
            n, d = next(it)
            if n != q.n:
                raise ValueError("Reordered requests")
            drafts[tag] = d
        initial = drafts[ORIGINAL]
        if any(d.first() != initial.first() for d in drafts.values()):
            raise ValueError("Initial decision drift")
        if not repeated(initial.words) and any(initial != drafts[k] for k in REPEATS):
            raise ValueError("Change before any repeat")
        yield q, drafts
    if any(next(it, None) for it in streams.values()):
        raise ValueError("Extra drafts")


def panel(score: Score, folder: Path, actions: Panels) -> None:
    """Use the same complete sample in every level and contrast."""
    events = declines(folder)
    sample = folder.name
    for q, answers in outcomes(folder):
        goal, seen, tail = references(score, q)
        base = answers[ORIGINAL]
        answers["author"] = goal
        scopes = ["all"]
        if repeated(base.words):
            scopes.append("original_repeat")
        if not any(score.overlap[2 * q.row : 2 * q.row + 2]):
            scopes.append("clear")
        values = {}
        for tag, d in answers.items():
            values[tag] = Counter(measure(goal, d, seen, tail))
            for scope in scopes:
                score.tables[(sample, scope, tag)].update(values[tag])
            if tag not in {ORIGINAL, "author"}:
                rows = events.pop((q.n, tag), [])
                audit = first(rows, d, base, goal)
                cause = rows[0]["cause"] if rows else "none"
                via = rows[0]["via"] if rows else "none"
                for key in (("all", "all"), (cause, via)):
                    actions[(sample, tag, *key)].update(audit)
        for a, b in PAIRS:
            after, before = answers[a], answers[b]
            diff = paired(values[b], values[a], before, after)
            diff.update(compare(after, before, goal))
            for scope in scopes:
                score.comparisons[(sample, scope, a, b)].update(diff)
    if events:
        raise ValueError("Extra decisions")


def run(split: str, *, pilot: bool) -> None:
    """Run the comparisons after sealing every draft."""
    base = home(pilot=pilot)
    root = base / "prose" / "free" / "echo" / split
    score = Score(base, split)
    actions: Panels = defaultdict(Counter)
    for name in GROUPS:
        panel(score, root / name, actions)
        print("Checked", name, flush=True)
    write(score.tables, root / "outcomes.tsv", ("sample", "scope", "method"))
    write(
        score.comparisons, root / "pairs.tsv", ("sample", "scope", "method", "baseline")
    )
    write(actions, root / "actions.tsv", ("sample", "method", "cause", "via"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    run(args.split, pilot=args.pilot)
