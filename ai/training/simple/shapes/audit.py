"""Check joint placement and ballot decisions with independent searches."""

from __future__ import annotations

from itertools import product
from typing import TYPE_CHECKING

from ai.training.simple.shapes.align import Alignment, Move
from ai.training.simple.shapes.extend import sites
from ai.training.simple.shapes.observe import load, read
from ai.training.simple.shapes.rows import WORK

if TYPE_CHECKING:
    from collections.abc import Sequence

    from ai.training.simple.shapes.ballot import Site
    from ai.training.simple.shapes.rows import Words


def exact_matches(one: Words, two: Words, end: str) -> tuple[Alignment, ...]:
    """Use all pairs of cuts and compare raw slices. No matching-pair table."""
    m = two.index(end)
    left: dict[tuple[int, int], int] = {}
    right: dict[tuple[int, int], int] = {}
    for u in range(max(2, m - 3), m + 1):
        for i in range(2, len(one) - 1):
            if one[i - 2 : i] != two[u - 2 : u] or not any(
                t.isalpha() for t in one[i - 2 : i]
            ):
                continue
            left[(i, u)] = max(
                k for k in range(2, min(i, u) + 1) if one[i - k : i] == two[u - k : u]
            )
    for v in range(m + 1, min(m + 7, len(two) - 1)):
        for j in range(2, len(one) - 1):
            if one[j : j + 2] != two[v : v + 2] or not any(
                t.isalpha() for t in one[j : j + 2]
            ):
                continue
            right[(j, v)] = max(
                k
                for k in range(2, min(len(one) - j, len(two) - v) + 1)
                if one[j : j + k] == two[v : v + k]
            )
    rows: dict[Alignment, tuple[int, int, int]] = {}
    for (i, u), (j, v) in product(left, right):
        if not 0 <= j - i <= 5:
            continue
        # Each removed interval is minimal, even if trimming an unchanged
        # edge would leave a flank consisting entirely of nonletters.
        old, new = one[i:j], two[u:v]
        if old and (old[:1] == new[:1] or old[-1:] == new[-1:]):
            continue
        a = left[(i, u)]
        b = right[(j, v)]
        rows[Alignment(i, j, u, v, a, b)] = a + b, min(a, b), -(j - i + v - u)
    if not rows:
        return ()
    highest = max(rows.values())
    return tuple(sorted(k for k, value in rows.items() if value == highest))


def confirm() -> None:
    """Check all emitted training placements and all unpaired flank correspondences."""
    data = load()
    n = k = 0
    for obs in read(WORK / "observed.tsv"):
        trial = exact_matches(obs.one, obs.two, data.end)
        if len(trial) != obs.ties or trial[0] != obs.alignment:
            raise ValueError(obs)
        n += 1
    path = WORK / "extended.tsv"
    used = {s.page for s in data.rows}
    changes = {
        (s.one[s.alignment.i : s.alignment.j], s.two[s.alignment.u : s.alignment.v])
        for s in data.rows
    }
    for a, b in zip(sites(path, split=True), sites(path, split=False), strict=True):
        if (a.before, a.after) not in changes or (a.before, a.after) != (
            b.after,
            b.before,
        ):
            raise ValueError((a, b))
        if (a.left[:2], a.right[:2]) != (b.left[:2], b.right[:2]):
            raise ValueError("Flank discrepancy")
        if a.page == b.page or a.page in used or b.page in used:
            raise ValueError("Independent page violation")
        k += 1
    print(n, "placements and", k, "further alignments verified")


def _count(source: Words, test: Words) -> int:
    return max(
        i for i in range(min(len(source), len(test)) + 1) if source[:i] == test[:i]
    )


def direct(text: Words, rows: Sequence[Site]) -> Move | None:
    """Compare every training witness to every exact copy of its interval."""
    totals: dict[tuple[Words, Words], set[int]] = {}
    matched: dict[Move, dict[tuple[int, int, int], set[int]]] = {}
    popular: dict[Move, int] = {}
    for s in rows:
        fields = s.before, s.after
        totals.setdefault(fields, set()).add(s.page)
        for i in range(2, len(text) - len(s.before) - 1):
            j = i + len(s.before)
            if text[i:j] != s.before:
                continue
            if not all(
                any(p.isalpha() for p in x) for x in (text[i - 2 : i], text[j : j + 2])
            ):
                continue
            move = Move(i, j, s.after)
            popular[move] = len(totals[fields])
            a = _count(text[:i][::-1], s.left)
            b = _count(text[j:], s.right)
            if a + b:
                score = int(min(a, b) > 0), a + b + j - i, min(a, b)
                matched.setdefault(move, {}).setdefault(score, set()).add(s.page)
    if not matched:
        # The first observed wording wins a tie at fixed location. At
        # equidistant locations the earliest occurrence in the source wins.
        if not popular:
            return None
        return max(
            popular,
            key=lambda m: (
                m.stop - m.first,
                popular[m],
                -abs(m.stop + m.first - len(text)),
                -m.first,
            ),
        )

    def score_move(m: Move) -> tuple[int, ...]:
        high = max(matched[m])
        return (*high, len(matched[m][high]), popular[m])

    return max(sorted(matched), key=score_move)


if __name__ == "__main__":
    confirm()
