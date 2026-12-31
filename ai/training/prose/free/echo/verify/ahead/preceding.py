"""Separate the warning, availability of words and exact placement at one shared cut."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING

from ai.training.prose.free.echo.verify.ahead.check import Menu, surplus

if TYPE_CHECKING:
    from ai.training.prose.free.echo.verify.ahead.check import Record
    from ai.training.prose.free.metrics import Result


def first(record: Record, draft: Result) -> tuple[int, Counter[str]]:
    """Inspect the last unaltered step before Combined would complete a repeat."""
    words = draft.words
    h = next(i for i in range(0, len(words), 6) if surplus(words[: i + 6]))
    totals = Counter(
        dict.fromkeys(
            (
                "n",
                "eligible",
                "safe_full_at_repeat",
                "warn",
                "length_also",
                "repetition_also",
                "clean_alternative",
                "any_full_next",
                "clean_full_next",
                "different_current",
                "different_next_witness",
                "only_repeating_full",
                "no_full_next",
                "no_clean_choice",
            ),
            0,
        )
    )
    totals["n"] = 1
    if h == 6:
        return h, totals
    k = h - 6
    upcoming = Menu(words[:h], record.states[words[:h]])
    possible = Menu(words[:k], record.states[words[:k]])
    selection = {
        tag: record.choices[tag][k // 6]
        for tag in ("ahead", "strict", "commit", "same_trigger", "repetition")
    }
    a = selection["ahead"]
    b = selection["same_trigger"]
    if a.start != k or a.direct or a != selection["strict"] or a != selection["commit"]:
        raise ValueError("Unexpected divergence")
    if a.warned != b.warned or bool(a.warned) != upcoming.alert("ahead"):
        raise ValueError("Different warning")
    totals["eligible"] = 1
    if not a.warned:
        totals["safe_full_at_repeat"] = 1
        return h, totals
    totals["warn"] = 1
    totals["length_also"] = int(upcoming.alert("length"))
    totals["repetition_also"] = int(upcoming.alert("repetition"))
    candidates = possible.complete() - possible.forbidden()
    if not any(possible.answers[i] != possible.answers[0] for i in candidates):
        totals["no_clean_choice"] = 1
        return h, totals
    totals["clean_alternative"] = 1
    if a.switched and not b.switched:
        raise ValueError("Safe full witness missing from unrestricted ballot")
    totals["any_full_next"] = int(b.switched)
    totals["clean_full_next"] = int(a.switched)
    totals["different_current"] = int(a.chosen != b.chosen)
    totals["different_next_witness"] = int(
        a.chosen == b.chosen and a.next_index != b.next_index
    )
    totals["only_repeating_full"] = int(b.switched and not a.switched)
    totals["no_full_next"] = int(not b.switched)
    return h, totals
