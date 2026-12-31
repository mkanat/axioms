"""Let an independent agreement with One decide even against a stronger default."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ai.training.prose.combined.live import selected

if TYPE_CHECKING:
    from ai.training.prose.live.engine import Decision, Evidence, Reader
    from ai.training.prose.live.names import Words

RULES = frozenset({"corroborate", "corroborate_col"})
SOURCES = (
    "fallback",
    "confirmed",
    "shorter",
    "direct",
    "first",
    "partner",
    "several",
    "tied",
    "restored",
    "training",
)


def choose(
    reader: Reader, e: Evidence, earlier: tuple[Words, ...], rule: str
) -> tuple[Decision, str]:
    """Make the next or whole decision from prompt and training only."""
    suffix = "_col" if rule.endswith("_col") else ""
    whole = not suffix
    name = (
        "short_one" + suffix if reader.pilot else selected()["six" if whole else "next"]
    )
    plain = reader.literal(e, "one" + suffix).reply
    base = reader.literal(e, name)

    def differs(a: Words, b: Words = plain) -> bool:
        return a != b if whole else a[:1] != b[:1]

    if base.reply and not base.reply[0]:
        return base, "fallback"
    moved = reader.decide(e, "shorter" if whole else "confirmed_col", earlier)
    if differs(moved.reply):
        return moved, "confirmed" if moved.via.startswith("confirmed") else "shorter"
    local = reader.decide(e, "history" + suffix, earlier)
    echo = len(e.prompt) >= 6 and local.reply == e.prompt[-6:]
    if local.via in {"earlier", "prefix"} and not echo:
        return local, "direct"
    if not whole or not earlier:
        change = reader.decide(e, "opening" if whole else "agreement", earlier)
        if differs(change.reply):
            return change, "first" if whole else "partner"
    joint = reader.decide(e, "joint" + suffix, earlier)
    if joint.via == "joint" + suffix:
        return joint, "several"

    def resolve() -> tuple[Decision, str]:
        trial = reader.decide(e, "J-elected", earlier)
        if differs(trial.reply, reader.decide(e, "T-any", earlier).reply):
            prior = reader.decide(e, "J-full", earlier)
            return trial, "restored" if trial.reply != prior.reply else "tied"
        return base, "fallback"

    return (
        resolve()
        if not whole or reader.literal(e, "one_col").reply == plain
        else (base, "fallback")
    )
