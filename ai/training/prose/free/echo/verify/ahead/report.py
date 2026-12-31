"""Read the author's words only after all opening, offer and decision checks."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.corpus.articles.lookup import mapped
from ai.training.prose.free.echo.verify.ahead.check import Menu, records, verify
from ai.training.prose.free.echo.verify.ahead.preceding import first
from ai.training.prose.free.echo.verify.ahead.write import TAGS
from ai.training.prose.free.metrics import LIMIT, cycle, prefix, reference, repeated
from ai.training.prose.free.sample import GROUPS, read
from ai.training.prose.free.score import check, load, write
from ai.training.prose.run import home

if TYPE_CHECKING:
    from ai.training.prose.free.echo.verify.ahead.check import Record
    from ai.training.prose.free.metrics import Result
    from ai.training.prose.free.score import Panels, Tally

PAIRS = (
    *(("ahead", tag) for tag in (*TAGS, "signed") if tag != "ahead"),
    ("never", "combined6"),
    ("hold", "never"),
    ("strict", "never"),
    ("length", "hold"),
)
OUTCOMES = (
    "finish",
    "long",
    "same",
    "repeats",
    "period",
    "early",
    "end",
    "exact",
    "real6",
    "real12",
    "real24",
    "real36",
)


def outcome(goal: Result, original: Result, d: Result) -> Tally:
    """Keep full length, terminal agreement and exact words distinct."""
    repeat = repeated(d.words)
    complete = not repeat and d.stop != "abstain"
    length = len(d.words)
    expected = len(goal.words)
    extent = prefix(goal.words, d.words)
    result = Counter(
        {
            "n": 1,
            "words": length,
            "author_repeats": int(repeated(goal.words)),
            "finish": int(complete),
            "long": int(complete and length >= len(original.words)),
            "same": int(
                complete and length == len(original.words) and d.stop == original.stop
            ),
            "repeats": int(repeat),
            "period": int(bool(cycle(d.words))),
            "end": int(d.stop == "End"),
            "limit": int(d.stop == "limit"),
            "abstain": int(d.stop == "abstain"),
            "early": int(d.stop == "End" and length < expected),
            "late": int(goal.stop == "End" and length > expected),
            "need_end": int(goal.stop == "End"),
            "end_location": int(
                goal.stop == "End" and d.stop == "End" and length == expected
            ),
            "exact_end": int(goal.stop == "End" and goal == d),
            "exact": int(goal == d),
            "real": extent,
        }
    )
    for h in (6, 12, 24, 36):
        result[f"n{h}"] = int(expected >= h)
        result[f"real{h}"] = int(extent >= h)
        result[f"through{h}"] = int(goal == d or extent >= h)
    return result


def change(old: Result, new: Result, goal: Result) -> Tally:
    """Measure the first difference between drafts, even when they later reconverge."""
    if old.first() != new.first():
        raise ValueError("First commitment changed")
    differs = old != new
    p = prefix(old.through, new.through)
    k = p // 6 * 6
    on = differs and old.through[:p] == goal.through[:p]
    step = differs and old.through[:k] == goal.through[:k]
    values = Counter(
        {
            "n": 1,
            "different": int(differs),
            "more_words": int(len(new.words) > len(old.words)),
            "fewer_words": int(len(new.words) < len(old.words)),
            "old_step_correct": int(
                step and old.through[k : k + 6] == goal.through[k : k + 6]
            ),
            "new_step_correct": int(
                step and new.through[k : k + 6] == goal.through[k : k + 6]
            ),
            "prior_step_wrong": int(differs and not step),
            "prior_word_wrong": int(differs and not on),
            "old_word_correct": int(
                on and old.through[p : p + 1] == goal.through[p : p + 1]
            ),
            "new_word_correct": int(
                on and new.through[p : p + 1] == goal.through[p : p + 1]
            ),
        }
    )
    for h in (6, 12, 24, 36):
        before = old.through[:h] == goal.through[:h]
        after = new.through[:h] == goal.through[:h]
        values[f"add_through{h}"] = int(after and not before)
        values[f"lose_through{h}"] = int(before and not after)
    return values


def effects(record: Record, tag: str, draft: Result, goal: Result) -> Tally:
    """Count all affected steps separately from affected continuations."""
    actions = record.choices[tag]
    triggered = switched = forced = ending = direct = followed = off = failed = 0
    for a in actions:
        k = a.start
        words = draft.words[:k]
        menu = Menu(words, record.states[words])
        if a.warned:
            triggered += 1
        if a.direct:
            direct += 1
        if a.chosen in menu.forbidden():
            if len(menu.forbidden()) == len(menu.answers):
                forced += 1
            else:
                ending += 1
        if a.switched:
            switched += 1
            off += int(words != goal.words[:k])
            q = draft.words[: k + 6]
            witness = record.states[q][a.next_index]
            followed += int(draft.through[k + 6 : k + 12] == witness)
            failed += int(draft.stop != "limit" and len(draft.words) < k + 12)
    return Counter(
        {
            "n": 1,
            "actions": len(actions),
            "drafts_direct": int(bool(direct)),
            "direct": direct,
            "drafts_warned": int(bool(triggered)),
            "warnings": triggered,
            "drafts_switched": int(bool(switched)),
            "switched": switched,
            "later_switches": max(0, switched - 1),
            "after_wrong_word": off,
            "witness_taken": followed,
            "short_next": failed,
            "forced_steps": forced,
            "drafts_forced": int(bool(forced)),
            "repeated_by_end_choice": ending,
        }
    )


class Score:
    """Compare on the entire panel, the original repeats and its complement."""

    def __init__(self, base: Path, part: str) -> None:
        """Open the references only after the verification pass."""
        data = base / "prose" / ("dev" if part == "pilot" else part)
        self.text = memoryview(mapped(data / "text")).cast("I")
        self.starts = memoryview(mapped(data / "starts")).cast("I")
        self.outcomes: Panels = defaultdict(Counter)
        self.pairs: Panels = defaultdict(Counter)
        self.effects: Panels = defaultdict(Counter)
        self.previous: Panels = defaultdict(Counter)

    def observe(
        self, panel: str, record: Record, drafts: dict[str, Result], goal: Result
    ) -> None:
        """Use the same goals, lengths and panel memberships for both sides."""
        base = drafts["combined6"]
        if repeated(base.words):
            h, steps = first(record, base)
            self.previous[(panel, "all")].update(steps)
            self.previous[(panel, str(h))].update(steps)
        scopes = ("all", "repeat" if repeated(base.words) else "other")
        counts = {tag: outcome(goal, base, d) for tag, d in drafts.items()}
        for tag, data in counts.items():
            for name in scopes:
                self.outcomes[(panel, name, tag)].update(data)
            if tag != "signed":
                steps = effects(record, tag, drafts[tag], goal)
                for name in scopes:
                    self.effects[(panel, name, tag)].update(steps)
        for new, old in PAIRS:
            fields = change(drafts[old], drafts[new], goal)
            for field in OUTCOMES:
                diff = counts[new][field] - counts[old][field]
                fields["add_" + field] = int(diff > 0)
                fields["lose_" + field] = int(diff < 0)
            for name in scopes:
                self.pairs[(panel, name, new, old)].update(fields)

    def panel(self, folder: Path, previous: Path) -> None:
        """Open the same original trials and the independent signed comparison."""
        streams = {tag: load(folder, tag) for tag in TAGS}
        streams["signed"] = load(previous, "signed")
        for q, rec in zip(
            read(folder / "openings.tsv"), records(folder / "trace.jsonl"), strict=True
        ):
            answers = {}
            for tag, stream in streams.items():
                n, answer = next(stream)
                if q.n != n or q.n != rec.n:
                    raise ValueError("Misaligned score")
                answers[tag] = answer
            start = self.starts[q.row] + q.cut
            stop = min(start + LIMIT, self.starts[q.row + 1] - 1)
            self.observe(
                folder.name, rec, answers, reference(tuple(self.text[start:stop]))
            )
        if any(next(s, None) for s in streams.values()):
            raise ValueError("Excess replies")


def run(part: str, output: Path) -> None:
    """Produce the four result tables for a single collection of drafts."""
    base = home(pilot=part == "pilot")
    path = base / "prose" / "free" / "echo"
    current = path / "verify" / "ahead" / part
    previous = path / ("dev" if part == "pilot" else part)
    for panel in GROUPS:
        check(previous / panel)
        print(panel, *verify(current / panel), flush=True)
    score = Score(base, part)
    for panel in GROUPS:
        score.panel(current / panel, previous / panel)
    output.mkdir(exist_ok=True, parents=True)
    fields = ("panel", "scope", "tag")
    write(score.outcomes, output / f"{part}.outcomes.tsv", fields)
    write(score.effects, output / f"{part}.steps.tsv", fields)
    write(score.previous, output / f"{part}.preceding.tsv", ("panel", "h"))
    write(score.pairs, output / f"{part}.pairs.tsv", (*fields, "against"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=("pilot", "dev", "test"))
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    run(args.part, args.output)
