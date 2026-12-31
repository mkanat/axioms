"""Stress tests chosen after inspecting the first-spelling exclusions."""

from __future__ import annotations

import argparse
from collections import defaultdict
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.movement_letters.motions import unique
from ai.training.movement_letters.panels import load
from ai.training.movement_letters.rotations.model import (
    OPPOSITE,
    Evidence,
    render,
    rotations,
)
from ai.training.movement_letters.rotations.samples import prompts
from ai.training.movement_letters.rotations.study import (
    Trial,
    bodies,
    exclusions,
    freeze,
    save,
    writing_table,
)
from ai.training.questions.panel import fingerprint

if TYPE_CHECKING:
    from ai.training.movement_letters.rotations.model import (
        Cuts,
    )
    from ai.training.movement_letters.rotations.study import (
        Series,
    )


def remove_substring(rows: Cuts, spelling: str) -> Evidence:
    """Remove every training witness carrying the spelling in either order."""
    return Evidence.learn(
        c for c in rows if all(spelling not in body for body in bodies((c,)))
    )


def rules(prompt: str, evidence: Evidence) -> dict[str, str]:
    """Compare both inventories with or without a restriction on length alone."""
    expected = evidence.roles.heads if prompt[-1] == "." else evidence.roles.openings
    lengths = set(map(len, expected))
    selected = frozenset(x for x in evidence.pooled if len(x) in lengths)
    restricted = Evidence(evidence.counts, evidence.roles, selected)
    replies = evidence.infer(prompt)
    return {
        "either": replies["either"],
        "length": restricted.infer(prompt)["either"],
        "second": replies["second"],
    }


def prepare() -> Series:
    """Recompute the length restriction inside every group exclusion."""
    rows = tuple(unique())
    series: Series = defaultdict(list)
    for end, target in OPPOSITE.items():
        for key, held, original in exclusions(rows, end):
            strict = remove_substring(rows, key[0])
            for source, e in (("train", original), ("substring", strict)):
                for cut in held:
                    second = (
                        cut.head in e.roles.heads
                        if end == "."
                        else cut.opening in e.roles.openings
                    )
                    prompt = render(cut, end)
                    replies = rules(prompt, e)
                    series[("first", source, end)].append(
                        Trial(prompt, replies, render(cut, target), key, second)
                    )
    evidence = Evidence.learn(rows)
    for source, uid, prompt in prompts():
        replies = rules(prompt, evidence)
        replies["seen"] = evidence.write(prompt)["seen"]
        series[("panel", source, prompt[-1])].append(Trial(prompt, replies, uid))
    return series


def location(prompt: str, reply: str, inventory: frozenset[str]) -> tuple[int, str]:
    """Recover the selected second piece and its offset from the original proposal."""
    end = prompt[-1]
    options = []
    for cut in rotations(prompt):
        first, second = (
            (cut.opening, cut.head) if end == "." else (cut.head, cut.opening)
        )
        if second in inventory and render(cut, OPPOSITE[end]) == reply:
            options.append((len(first), -len(second), second))
    start, _, piece = min(options)
    return start, piece


def intrusions(out: Path, trials: Series) -> None:
    """Count alternatives preempting a successful directed movement when pooled."""
    rows = tuple(unique())
    full = Evidence.learn(rows)
    folds = {(end, key): e for end in OPPOSITE for key, _, e in exclusions(rows, end)}
    references = load("test") | load("transfer")
    events: dict[tuple[str, str, str, str], list[tuple[str, ...]]] = defaultdict(list)
    for (task, source, end), cases in trials.items():
        if source == "substring":
            continue
        for t in cases:
            answer = (
                references[t.target].string
                if task == "panel"
                else fingerprint((t.target,))
            )
            right, mixed = t.replies["second"], t.replies["either"]
            if right == mixed or fingerprint((right,)) != answer:
                continue
            e = folds[(end, t.omitted)] if t.omitted else full
            inventory = e.roles.heads if end == "." else e.roles.openings
            expected, _ = location(t.prompt, right, inventory)
            start, piece = location(t.prompt, mixed, e.pooled)
            if start > expected:
                raise ValueError("A superset must include the earlier candidate")
            position = "earlier" if start < expected else "same"
            events[(task, end, position, piece)].append(t.omitted)
            events[(task, end, "all", "all")].append(t.omitted)
    save(
        out,
        "intrusions.tsv",
        "task input position pooled_second gains groups",
        [
            [*k, len(v), len(set(v)) if k[0] == "first" else "-"]
            for k, v in sorted(events.items())
        ],
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    predictions = prepare()
    freeze(args.out, {}, predictions)
    writing_table(args.out, predictions)
    intrusions(args.out, predictions)
