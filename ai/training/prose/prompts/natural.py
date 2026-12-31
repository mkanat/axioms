"""Compare the unaided continuations and the separate sweep over the original positions."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.prompts.audit import DIRECT, bundle
from ai.training.prose.prompts.prepare import natural
from ai.training.prose.prompts.stream import TRACKS
from ai.training.prose.prompts.tables import REPORTS, Table

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.prompts.audit import Book
    from ai.training.prose.prompts.prepare import TestCase
    from ai.training.prose.prompts.stream import Response, Strings

LIMITS = {"sweep": (1, 6), "free": (1, 6, 12, 36), "control": (1, 6, 12, 36)}
PRIMARY = {
    "combined": ("literal", "history", "one", "copy_last"),
    "word_combined": ("word_literal", "word_history", "one", "copy_last"),
    "history": ("literal", "copy_last"),
    "word_history": ("word_literal", "copy_last"),
}


def contains(words: Strings, target: Strings) -> bool:
    """Require at least one Mass and contiguous support within the relevant row."""
    n = len(target)
    return bool(
        n and any(words[i : i + n] == target for i in range(len(words) - n + 1))
    )


def duplicate(words: Strings) -> bool:
    """Return whether a complete six occurs twice, overlaps included."""
    return (
        len(words) > 6
        and len({words[i : i + 6] for i in range(len(words) - 5)}) < len(words) - 5
    )


def run(words: Strings) -> bool:
    """Flag three immediate copies of a block of length one through six."""
    return any(
        words[i : i + 3 * d] == words[i : i + d] * 3
        for d in range(1, 7)
        for i in range(len(words) - 3 * d + 1)
    )


def length_tag(q: TestCase) -> str:
    """Separate short paragraphs where the horizon may include End."""
    return "long" if int(q.family.rsplit("-", 1)[1]) <= 9 else "short"


def outcome(q: TestCase, r: Response, unknown: set[str]) -> dict[str, int]:
    """Count real positions, versus exact completion through any earlier End."""
    mode = q.text.track
    n = len(r.words)
    cap = TRACKS[mode]
    goal = q.expected.words
    visible = tuple(q.text.prompt.split())
    rows = [tuple(line.split()) for line in q.text.earlier]
    unknown_next = bool(goal and goal[0] in unknown)
    hits: dict[str, int] = {
        "n": 1,
        "real_next": bool(goal),
        "any_word": bool(n),
        "next_goal": r.first(1) == q.expected.first(1),
        "next_word": bool(goal and r.words[:1] == goal[:1]),
        "end_due": not goal,
        "end_now": not n and r.stop == "End",
        "end_now_correct": not (n or goal) and r.stop == "End",
        "abstain": r.stop == "abstain",
        "end": r.stop == "End",
        "end_exact_position": r.stop == "End" and n == len(goal),
        "limit": r.stop == "limit",
        "shorter": r.stop == "End" and n < len(goal),
        "longer": n > len(goal),
        "printed": n,
        "unknown_next": unknown_next,
        "unknown_right": unknown_next and r.words[:1] == goal[:1],
        "new_prompt_word": bool(unknown.intersection(visible)),
    }
    for k in LIMITS[mode][1:]:
        ok = r.first(k) == q.expected.first(k)
        real = k <= len(goal)
        hits[f"eligible{k}"] = real
        hits[f"real{k}"] = ok and real
        hits[f"through{k}"] = ok
        hits[f"cut_short{k}"] = ok and not real
        hits[f"reached{k}"] = n >= k
    if cap > 6:
        hits.update(
            repeated_six=duplicate(r.words),
            triple=run(r.words),
            echoes_prompt=any(
                contains(visible, r.words[i : i + 6]) for i in range(n - 5)
            ),
            echoes_earlier=any(
                contains(prev, r.words[i : i + 6])
                for prev in rows
                for i in range(n - 5)
            ),
        )
    if cap >= 6:
        hits.update(
            repeats_tail=(len(visible) >= 6 and r.words[:6] == visible[-6:]),
            repeats_any_six=(
                n >= 6
                and (
                    contains(visible, r.words[:6])
                    or any(contains(row, r.words[:6]) for row in rows)
                )
            ),
        )
    return hits


class Contest(NamedTuple):
    """Compare two full replies after independently censoring at the same window."""

    reference: Response
    primary: Response


class Changes:
    """Paired differences with the original passage as the grouping unit."""

    def __init__(self) -> None:
        """Keep every win and loss, along with the direction across passages."""
        self.table = Table("test", "method", "versus", "window")
        self.movements: dict[tuple[str, ...], Counter[str]] = defaultdict(Counter)

    def add(self, q: TestCase, result: Contest, name: str, other: str) -> None:
        """All shorter passages are eligible for the through-End comparison."""
        track = q.text.track
        experiment = track if track != "control" else q.tag
        for k in LIMITS[track]:
            a, b = result.reference.first(k), result.primary.first(k)
            expected = q.expected.first(k)
            gain = b == expected and a != b
            loss = a == expected and a != b
            real = len(q.expected.words) >= k
            tag = (experiment, name, other, str(k))
            self.table.add(
                tag,
                n=1,
                changed=a != b,
                gain=gain,
                loss=loss,
                real_gain=real and gain,
                real_loss=real and loss,
            )
            self.movements[tag][q.family] += gain - loss

    def done(self, dest: Path) -> None:
        """Report both extreme passages and leave-one-passage ranges for the raw difference."""
        for tag, delta in self.movements.items():
            net = delta.total()
            self.table.add(
                tag,
                passages=len(delta),
                better=sum(x > 0 for x in delta.values()),
                worse=sum(x < 0 for x in delta.values()),
                net=net,
                omit_low=net - max(delta.values()),
                omit_high=net - min(delta.values()),
            )
        self.table.save(dest, "changes")


def measure(book: Book, unknown: set[str], dest: Path = REPORTS) -> None:
    """Score current-only, past-swapped and complete-context conditions side by side."""
    scores = Table("test", "method", "group")
    changes = Changes()
    references = {}
    for q in natural():
        table = book[q.text.code()]
        track = q.text.track
        label = q.tag if track == "control" else track
        if track == "free":
            references[q.family] = table
        for m, row in table.items():
            values = outcome(q, row, unknown)
            groups = ["all", length_tag(q)]
            if track != "control":
                groups.append(q.family.rsplit("-", 1)[0])
            for group in groups:
                scores.add((label, m, group), **values)
            if track == "control":
                changes.add(q, Contest(row, references[q.family][m]), m, label)
            elif m in PRIMARY:
                for other in PRIMARY[m]:
                    changes.add(q, Contest(table[other], row), m, other)
    scores.save(dest, "natural")
    changes.done(dest)


def check_cuts(book: Book) -> None:
    """Releasing a longer writing budget cannot change the first six."""
    seen: dict[tuple[str, str], dict[str, Response]] = {}
    for q in natural():
        key = (q.family, q.text.prompt)
        rows = book[q.text.code()]
        if q.text.track == "free":
            seen[key] = rows
        elif q.text.track == "sweep" and key in seen:
            expected = seen.pop(key)
            for m, y in rows.items():
                if y != expected[m].first(6):
                    raise ValueError((q.family, m, "different first six"))
    if seen:
        raise ValueError("Missing free cuts in sweep")


if __name__ == "__main__":
    data = bundle().book(*LIMITS)
    check_cuts(data)
    measure(
        data, set((DIRECT / "spellings.tsv").read_text(encoding="utf-8").splitlines())
    )
