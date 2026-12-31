"""Check the first failure, stopping positions and repetition in a complete draft."""

from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from ai.training.prose.live.names import Words

DEPTH = (1, 6, 12, 24, 36)
LIMIT = 36


class Result(NamedTuple):
    """An observable run of real Masses. Ends do not occupy the written array."""

    words: Words
    stop: str

    @property
    def through(self) -> Words:
        """Count a predicted End as a position for exact matching."""
        return (*self.words, 0) if self.stop == "End" else self.words

    def first(self) -> Words:
        """Detect equal first blocks, including immediate End or abstention."""
        return self.through[:6]


def reference(remainder: Words) -> Result:
    """Leave an End immediately after the 36th Mass outside the horizon."""
    return Result(remainder[:LIMIT], "End" if len(remainder) < LIMIT else "limit")


def prefix(a: Words, b: Words) -> int:
    """Length of common opening, up to and excluding the first disagreement."""
    for k, (x, y) in enumerate(zip(a, b, strict=False)):
        if x != y:
            return k
    return min(len(a), len(b))


def repeated(words: Words) -> bool:
    """Check for two occurrences of an exact six, allowing overlap."""
    return (
        len(words) > 6
        and len({words[i : i + 6] for i in range(len(words) - 5)}) < len(words) - 5
    )


def cycle(words: Words) -> int:
    """Smallest period repeated three times (and for six positions) at the end."""
    for size in range(1, len(words) // 3 + 1):
        width = max(6, 3 * size)
        if len(words) >= width and words[-width:-size] == words[-width + size :]:
            return size
    return 0


def measure(
    goal: Result, draft: Result, seen: set[Words], tail: Words
) -> dict[str, int]:
    """Count all openings even when zero new words were supplied."""
    exact = prefix(goal.through, draft.through)
    real = min(exact, len(goal.words))
    a, b = len(goal.words), len(draft.words)
    ended = draft.stop == "End"
    wanted = goal.stop == "End"
    left = cycle(draft.words)
    copied = sum(draft.words[i : i + 6] in seen for i in range(b - 5))
    figures = {
        "n": 1,
        "words": b,
        "real_correct": real,
        "next": int(exact > 0),
        "end": int(ended),
        "need_end": int(wanted),
        "end_at_target": int(ended and wanted and a == b),
        "end_with_text": int(ended and draft == goal),
        "early": int(ended and b < a),
        "late": int(wanted and b > a),
        "abstain": int(draft.stop == "abstain"),
        "limit": int(draft.stop == "limit"),
        "immediate": int(ended and not b),
        "through": int(draft == goal),
        "six_repeated": int(repeated(draft.words)),
        "possible_sixes": max(b - 5, 0),
        "copied_sixes": copied,
        "supplied": int(copied > 0),
        "echo": int(b >= 6 and draft.words[:6] == tail),
        "period": int(bool(left)),
        "period_at_cap": int(bool(left) and b == LIMIT),
        "period_6": int(left == 6),
        "error_then_wrote": int(b > real + 1),
        "error_at_cap": int(real < b and b == LIMIT),
        "continued_after": max(0, b - real - 1),
    }
    for h in DEPTH:
        figures[f"n{h}"] = int(a >= h)
        figures[f"correct{h}"] = int(real >= h)
        figures[f"through{h}"] = int(exact >= h or draft == goal)
        figures[f"wrote{h}"] = int(b >= h)
    return figures
