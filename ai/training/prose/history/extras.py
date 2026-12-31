"""Propose the secondary article interventions from a live training ballot."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING

from ai.training.prose.history.columns import EXCHANGES, Columns
from ai.training.prose.history.live import HORIZON

if TYPE_CHECKING:
    from collections.abc import Sequence

type Words = tuple[int, ...]
SECONDARY = ("J-rest", "E-rest", "E-rare", "E-top", "J-phrase")
LABELS = (*SECONDARY, *EXCHANGES)
# This intervention has J-full as its fallback. Keep it distinct from LABELS.
ELECTED = "J-elected"


def _tail(text: Sequence[int], p: int) -> Words:
    values = tuple(text[p + 1 : p + HORIZON + 1])
    if 0 in values:
        values = values[: values.index(0)]
    return values + (0,) * (HORIZON - len(values))


def _choose(rows: list[Words]) -> Words:
    for k in range(HORIZON):
        winners = Counter(row[k] for row in rows)
        choice = winners.most_common(1)[0][0]
        rows = [row for row in rows if row[k] == choice]
        if len(rows) == 1 or not choice:
            break
    return rows[0]


def _slot(
    proposal: Words,
    rows: Sequence[Sequence[int]],
    counts: Counter[int],
    letters: Sequence[int],
    allowed: set[int] | None,
) -> Words:
    original = proposal[-HORIZON:]
    first = len(proposal) - HORIZON
    rank = (0, 0, 0, 0)
    votes: Counter[int] = Counter()
    for k in range(HORIZON - 1):
        if not original[k + 1]:
            break
        if (
            not letters[original[k]]
            or counts[original[k]]
            or (allowed is not None and k not in allowed)
        ):
            continue
        i = first + k
        for row in rows:
            for p in range(1, len(row) - 1):
                if (
                    row[p - 1] != proposal[i - 1]
                    or row[p + 1] != proposal[i + 1]
                    or not letters[row[p]]
                ):
                    continue
                left = right = 1
                while left < min(p, i) and row[p - left - 1] == proposal[i - left - 1]:
                    left += 1
                while (
                    p + right + 1 < len(row)
                    and i + right + 1 < len(proposal)
                    and row[p + right + 1] == proposal[i + right + 1]
                ):
                    right += 1
                order = (left + right, min(left, right), left, -k)
                if order > rank:
                    rank = order
                    votes.clear()
                if order == rank:
                    votes[row[p]] += 1
    k = -rank[-1]
    if votes:
        x = votes.most_common(1)[0][0]
        if counts[x] >= 2:
            return (*original[:k], x, *original[k + 1 :])
    return original


def _marks(
    original: Words, candidates: list[Words], letters: Sequence[int]
) -> set[int]:
    return {
        k
        for k in range(HORIZON - 1)
        if original[k + 1]
        and letters[original[k]]
        and any(
            letters[c[k]]
            and c[k] != original[k]
            and c[:k] == original[:k]
            and c[k + 1 :] == original[k + 1 :]
            for c in candidates
        )
    }


def elected(  # ruff: ignore[too-many-arguments, too-many-positional-arguments]
    prefix: Sequence[int],
    earlier: Sequence[Sequence[int]],
    column: int,
    witnesses: Sequence[int],
    text: Sequence[int],
    letters: Sequence[int],
    counts: Sequence[int],
) -> Words:
    """Return J-elected's changed six positions or () to retain J-full.

    Use the same inputs as live(). Take J-full with One column fallback,
    mark all variable slots, then try a replacement only at those slots.
    """
    if not 2 <= len(witnesses) <= 256:
        return ()
    if not prefix or not column or column not in witnesses:
        raise ValueError("Expected a visible prefix and One column witness")
    candidates = [_tail(text, p) for p in sorted(witnesses)]
    supplied = tuple(prefix)
    history = tuple(x for row in earlier for x in (*row, 0))
    vote = Columns(supplied, {"E": history, "P": supplied}, letters, counts)
    original = candidates[vote.decide("J.full", candidates)]
    varied = _marks(original, candidates, letters)
    if not varied:
        return ()
    answer = _slot(
        (*prefix, *original),
        [*earlier, prefix],
        Counter((*history, *prefix)),
        letters,
        varied,
    )
    return answer if answer != original else ()


def _phrase(
    rows: Sequence[Sequence[int]], candidates: list[Words], letters: Sequence[int]
) -> list[Words]:
    # No alignment can cross a visible paragraph boundary.
    sought = {c[:2] for c in candidates if c[1]}
    visible: set[Words] = set()
    for row in rows:
        for j in range(len(row) - 1):
            if (row[j], row[j + 1]) in sought:
                visible.update(
                    tuple(row[j : j + n])
                    for n in range(2, min(HORIZON, len(row) - j) + 1)
                )
    for n in range(HORIZON, 1, -1):
        surviving = [
            c for c in candidates if c[:n] in visible and any(letters[x] for x in c[:n])
        ]
        if surviving:
            return surviving
    return []


# Pass the three existing reader tables by reference, avoiding another wrapper.
def live(  # ruff: ignore[too-many-arguments, too-many-positional-arguments]
    prefix: Sequence[int],
    earlier: Sequence[Sequence[int]],
    column: int,
    witnesses: Sequence[int],
    text: Sequence[int],
    letters: Sequence[int],
    counts: Sequence[int],
) -> dict[str, Words]:
    """Return changed six-position replies, keyed by label, with One column fallback.

    Use only the compact One ballot, at width >= 3 and with 2 to 256 sites.
    For other inputs pass no witnesses. The prefix and prior paragraphs have no
    End markers. The column and witness positions point at the last aligned
    training Mass. The training text and cumulative counts are integer arrays.
    Supply alphabetic flags for all spellings, including unknowns.
    """
    if not 2 <= len(witnesses) <= 256:
        return {}
    if not prefix or not column or column not in witnesses:
        raise ValueError("Expected a visible prefix and One column witness")
    original = _tail(text, column)
    candidates = [_tail(text, p) for p in sorted(witnesses)]
    supplied = tuple(prefix)
    history = tuple(x for row in earlier for x in (*row, 0))
    out = Columns(supplied, {"E": history, "P": supplied}, letters, counts).changes(
        candidates, original
    )
    old = Counter(w for row in earlier for w in row)
    together = old.copy()
    together.update(prefix)
    rows = [*earlier, prefix]
    varied = _marks(original, candidates, letters)
    if varied:
        for label, source, inventory in (
            ("E-rest", earlier, old),
            ("J-rest", rows, together),
        ):
            # Rank every slot before checking its mark. A higher-ranked
            # unmarked slot can therefore preclude a lower-ranked one.
            changed = _slot((*prefix, *original), source, inventory, letters, None)
            if any(changed[k] != original[k] for k in varied):
                out[label] = changed

    support = Counter(c[0] for c in candidates)
    top = [c for c in candidates if support[c[0]] == support[original[0]]]
    if len(top) <= 1:
        return out
    rare = [
        c
        for c in top
        if any(letters[x] and old[x] and counts[x + 1] - counts[x] < 4096 for x in c)
    ]
    if 0 < len(rare) < len(top):
        winner = _choose(rare)
        if winner != original:
            out["E-top"] = winner
            if (
                winner[0] != original[0]
                and letters[winner[0]]
                and not together[winner[0]]
            ):
                out["E-rare"] = winner
    phrases = _phrase(rows, top, letters)
    if 0 < len(phrases) < len(top):
        winner = _choose(phrases)
        if winner != original:
            out["J-phrase"] = winner
    return out
