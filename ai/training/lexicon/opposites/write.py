"""Publish all next positions for every possible visible origin before evaluation."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.lexicon.opposites.exclude import vocabulary
from ai.training.lexicon.opposites.screen import OUT

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.lexicon.opposites.exclude import Mass

type Ranking = tuple[int, int, int, int]
type Winners = dict[str, Ranking]
type Exclusions = dict[tuple[int, int], tuple[int, int]]

SIMPLE = (
    "popular",
    "slots",
    "narrow",
    "near",
    "reversal",
    "inside",
    "left",
    "split",
    "after",
    "joint",
    "direction",
    "mixed",
    "mixed_gap",
    "retry",
)
METHODS = (
    "visible",
    "last",
    "pool",
    "without",
    "restricted",
    *SIMPLE,
    "other",
    "other_inside",
    "use",
)


class Origin(NamedTuple):
    """The earlier positions and the interior have separate direct controls."""

    channel: int
    gap: int
    parent: int


class Vote(NamedTuple):
    """The modal occupant in the books, and the best eligible exchange."""

    y: int
    total: int
    alternative: int
    occurrences: int


def prior() -> dict[tuple[int, int], Vote]:
    """Read modal votes, including cases where the winning answer is End."""
    result = {}
    with (OUT / "modes").open() as f:
        for line in f:
            c, x, y, _, _, _, n, w, _, _, _, m = map(int, line.split())
            result[(c, x)] = Vote(y, n, w, m)
    return result


def passages() -> list[Origin]:
    """Recover shorter compatible openings before literal interpretation."""
    rows = []
    with (OUT / "channels").open() as f:
        for line in f:
            r, g, n, _, *k = map(int, line.split())
            rows.append((2 * r + 1, 2 * g, k[:n]))
    gaps = sorted({g for _, g, _ in rows})
    out = [Origin(g, g, 0) for g in gaps]
    for q, g, history in rows:
        less = [
            p
            for p, h, prior in rows
            if h == g and len(prior) < len(history) and history[-len(prior) :] == prior
        ]
        if len(less) > 1:
            raise ValueError("Ambiguous shorter opening")
        out.append(Origin(q, g, less[0] if less else 0))
    return out


def evidence() -> Iterator[tuple[str, str, dict[str, int]]]:
    """Read the verified position counts without any external classification."""
    with (OUT / "evidence").open() as f:
        names = next(f).split()
        for row in f:
            i, x, y, *rest = row.split()
            values = dict(zip(names[3:], map(int, rest), strict=True))
            values["index"] = int(i)
            yield x, y, values


def general(m: Mass, d: dict[str, int], *, forward: bool) -> dict[str, int]:
    """Measure support for this specific partner."""
    core = d["inside_books"]
    earlier = d["left_books"]
    full = d["joint_books"]
    return {
        "popular": m.book_tokens,
        "slots": d["slots"],
        "narrow": d["narrow"],
        "near": d["all_books"],
        "reversal": d["reversed"],
        "inside": core,
        "left": earlier,
        "split": min(core, earlier),
        "after": d["after_books"],
        "joint": full,
        "direction": d["before_books" if forward else "back_books"],
        "mixed": d["mixed"],
        "mixed_gap": d["mixed_inside"],
        "retry": full if full >= 2 else 0,
    }


def exclusions() -> Exclusions:
    """Count books contributing only at a particular interior."""
    result = {}
    with (OUT / "excluding").open() as f:
        for row in f:
            i, g, n, m = map(int, row.split())
            result[(i, g)] = (n, m)
    return result


def rank(best: Winners, kind: str, n: int, slots: int, m: Mass) -> None:
    """Resolve ties by more shared utterances, then book frequency and earlier ID."""
    candidate = (n, slots, m.book_tokens, -m.code)
    if kind not in best or best[kind] < candidate:
        best[kind] = candidate


def offers(words: dict[str, Mass], gaps: list[int]) -> dict[int, Winners]:
    """Allow all eligible occupants in both directions, leaving no missing answers."""
    result: dict[int, Winners] = defaultdict(dict)
    leave = exclusions()
    for x, y, d in evidence():
        moving = {}
        for g in gaps:
            c, j = leave.get((d["index"], g // 2), (0, 0))
            moving["other" + str(g)] = d["joint_books"] - j
            moving["other_inside" + str(g)] = d["inside_books"] - c
        for a, b in ((x, y), (y, x)):
            best = result[words[a].code]
            m = words[b]
            for k, n in general(m, d, forward=(a == x)).items():
                tie = d["mixed"] if k == "retry" else d["slots"]
                rank(best, k, n, tie, m)
            for k, n in moving.items():
                rank(best, k, n, d["slots"], m)
    return result


class Answer(NamedTuple):
    """Direct support and proposed continuations from independent word exchanges."""

    exact: int
    eligible: int
    earlier: int
    joint: int
    other: int
    words: tuple[int, ...]


def answer(
    r: Origin, x: int, best: Winners, literal: dict[tuple[int, int], Vote]
) -> Answer:
    """Use the exact onset first and a shorter suffix whenever direct evidence runs out."""
    q, g, parent = r
    whole = literal.get((q, x))
    bare = literal.get((g, x))
    smaller = literal.get((parent, x))
    exact = whole or smaller
    pool = literal[(g, 0)]
    last = bare or pool
    direct = exact or last
    restricted = next(
        (w.alternative for w in (whole, smaller, bare) if w and w.occurrences),
        -best["slots"][3],
    )
    cross = best["other" + str(g)]
    joint = best["joint"][0]
    # Leave literal matches intact. Only transfer on an unsupported earlier origin.
    use = -best["joint"][3] if q != g and not exact and joint >= 2 else direct.y
    proposals = (
        direct.y,
        last.y,
        pool.y,
        literal.get((q, 0), pool).y,
        restricted,
        *(-best[k][3] for k in SIMPLE),
        -cross[3],
        -best["other_inside" + str(g)][3],
        use,
    )
    return Answer(
        whole.total if whole else 0,
        whole.occurrences if whole else 0,
        exact.total if exact else 0,
        joint,
        cross[0],
        proposals,
    )


def run() -> None:
    """Freeze every hypothetical prefix response in one stable order."""
    forms = passages()
    words = vocabulary()
    best = offers(words, [r.gap for r in forms if r.channel == r.gap])
    literal = prior()
    counter: Counter[str] = Counter()
    with (OUT / "forecast").open("w") as f:
        print(
            "channel gap x exact eligible earlier joint_support other_support",
            *METHODS,
            file=f,
        )
        for r in forms:
            for x, h in sorted(best.items()):
                a = answer(r, x, h, literal)
                print(r.channel, r.gap, x, *a[:-1], *a.words, file=f)
                counter["all"] += 1
                counter["prior"] += a.exact > 0
                counter["apply"] += (
                    r.channel != r.gap and not a.earlier and a.joint >= 2
                )
                counter["change"] += a.words[0] != a.words[-1]
    print("possible requests", len(best), len(forms), counter)


if __name__ == "__main__":
    run()
