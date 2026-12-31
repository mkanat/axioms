"""Properties forced by duplicating words while retaining every paragraph boundary."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ai.training.prose.scale.copies.prepare import FACTORS

if TYPE_CHECKING:
    from ai.training.prose.live.names import Words
    from ai.training.prose.scale.copies.run import Site

type Observations = dict[str, tuple[Site, dict[str, Words]]]
BOTH = ("", "_col")


def cap(old: Site, k: int) -> bool:
    """Identify an alignment losing its compact witness list."""
    return old.width >= 3 and 0 < old.sites <= 256 < k * old.sites


def support(old: Site, k: int, new: Site, *, separate: bool) -> None:
    """All the same origins still align, with k times as many observations."""
    if new.n != old.n:
        raise ValueError("Opening mismatch")
    expected = (
        old.width,
        k * old.sites,
        (k if separate else 1) * old.pages,
        k * old.votes,
        k * old.first_votes,
        old.flags,
    )
    if new[1:7] != expected:
        raise ValueError((old, k, new, "Changed longest alignment"))
    if not separate:
        expected = (
            old.three_width,
            k * old.three_sites,
            old.three_pages,
            k * old.three_votes,
            k * old.three_first,
            old.three_flags,
        )
    if new[7:13] != expected:
        raise ValueError((old, k, new, "Wrong support after repetition"))
    for prior, now in ((old.whole, new.whole), (old.column, new.column)):
        wanted = 0 if cap(old, k) else prior
        if separate and wanted:
            # Other copies guarantee another label. Different Y is
            # still required unless the proposal passed by boundary.
            wanted |= 8
            if wanted & 16:
                wanted |= 2
        if now != wanted:
            raise ValueError((old, k, new, "Inconsistent placement permission"))


def same_labels(old: Site, table: Observations, k: int, suffix: str) -> None:
    """When every label stays fixed, only the compact cap and joint ballot can matter."""
    before = table["once"][1]
    same = table[f"same{k}"][1]
    new = table[f"new{k}"][1]
    for key in ("one", "short_one", "history"):
        if not (before[key + suffix] == same[key + suffix] == new[key + suffix]):
            raise ValueError((old, k, key, "Changed invariant"))
    if (
        before["three" + suffix] != same["three" + suffix]
        or new["three" + suffix] != before["one" + suffix]
    ):
        raise ValueError((old, k, "Three differs from forced ballot"))
    if cap(old, k):
        if same["confirmed" + suffix] != before["one" + suffix]:
            raise ValueError((old, k, "Transfer outside cap"))
    else:
        for key in ("confirmed", "no_joint"):
            if same[key + suffix] != before[key + suffix]:
                raise ValueError((old, k, key, "Changed without cap loss"))
        if (
            same["joint" + suffix] == before["joint" + suffix]
            and same["text" + suffix] != before["text" + suffix]
        ):
            raise ValueError((old, k, "Unexplained new text"))


def different_labels(table: Observations, k: int, suffix: str) -> None:
    """Check that identity can affect Text through confirmation alone."""
    key = f"same{k}"
    other = f"new{k}"
    counts, before = table[key]
    changed, after = table[other]
    for name in ("joint", "no_confirmed"):
        if before[name + suffix] != after[name + suffix]:
            raise ValueError((counts, k, name, "Unexpected use of labels"))
    if before["confirmed" + suffix] == after["confirmed" + suffix]:
        for name in ("text", "no_joint"):
            if before[name + suffix] != after[name + suffix]:
                raise ValueError((counts, k, name, "Unexpected label sensitivity"))
    else:
        j = -1 if suffix else -2
        if counts[j] != 17 or changed[j] != 27:
            raise ValueError((counts, changed, "No new placement support"))


def verify(table: Observations) -> None:
    """Check every site field and every constrained answer on this prompt."""
    old, once = table["once"]
    for k in FACTORS:
        same, shared = table[f"same{k}"]
        new, separate = table[f"new{k}"]
        support(old, k, same, separate=False)
        support(old, k, new, separate=True)
        if not (once["earliest"] == shared["earliest"] == separate["earliest"]):
            raise ValueError("Unweighted source changed")
        for suffix in BOTH:
            same_labels(old, table, k, suffix)
            different_labels(table, k, suffix)
