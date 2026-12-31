"""Take the same first applicable intervention on a new free prompt."""

from __future__ import annotations

import re
from functools import cache
from typing import TYPE_CHECKING

from ai.training.prose.prepare import HERE

if TYPE_CHECKING:
    from ai.training.prose.live.engine import Decision, Evidence, Reader
    from ai.training.prose.live.names import Words

RULES = frozenset({"combined", "combined_col", "text", "text_col"})


@cache
def selected() -> dict[str, str]:
    """Read the full development choices once, without any result tables."""
    path = HERE / "literal" / "selected.hpp"
    source = path.read_text(encoding="utf-8")
    rules = dict(re.findall(r"constexpr Rule chosen_(next|six) = ([a-z_]+);", source))
    if rules.keys() != {"next", "six"}:
        raise ValueError("Incomplete literal selection")
    return rules


def decide(
    reader: Reader, e: Evidence, earlier: tuple[Words, ...], rule: str
) -> Decision:
    """Use either a complete 2026 index or a local text with no additional tables."""
    suffix = "_col" if rule.endswith("_col") else ""
    whole = not suffix
    external = rule.startswith("combined")
    before = reader.literal(e, "one" + suffix)
    if reader.pilot or not external:
        base = "short_one" + suffix
    else:
        base = selected()["six" if whole else "next"]
    fallback = reader.literal(e, base)
    if fallback.reply and not fallback.reply[0]:
        return fallback

    def changed(d: Decision) -> bool:
        if whole:
            return d.reply != before.reply
        return d.reply[:1] != before.reply[:1]

    both = not whole or reader.literal(e, "one_col").reply == before.reply
    for label, active in (
        ("confirmed" + suffix, True),
        ("history" + suffix, True),
        ("opening" + suffix, external and not earlier),
        ("J-rest", both),
        ("agreement", external and not whole),
        ("joint" + suffix, True),
        ("J-both", both),
    ):
        if active:
            d = reader.decide(e, label, earlier)
            if (
                label.startswith("history")
                and len(e.prompt) >= 6
                and d.reply == e.prompt[-6:]
            ):
                continue
            if changed(d):
                return d
    return fallback
