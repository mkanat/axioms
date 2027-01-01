"""Nominate every mapping before seeing the held sentence context."""

from __future__ import annotations

from .common import Pair, choices, frequency, held, novelty, record, save, table
from .encode import HERE, digest

REPS = ("full", "near", "joint")
MODES = ("dir", "union", "balanced")
SIZE = 640


def pool() -> list[str]:
    """Choose the same underlying words for every method."""
    return sorted(
        (
            a
            for a in held("dev")
            if frequency().get(a, 0) >= 20
            and all((a, m) in choices(rep) for rep in REPS for m in MODES)
        ),
        key=lambda a: digest("cross-2027/" + a),
    )


def control(a: str) -> Pair:
    """Uniform reproducible index into a count-matched inventory."""
    counts = frequency()
    opts = sorted(
        b
        for b, n in counts.items()
        if b.isalpha() and a != b and counts[a] <= 2 * n and n <= 2 * counts[a]
    )
    return Pair(a, opts[int(digest("control-word/" + a), 16) % len(opts)], 0, 0, 0)


def directions() -> list[Pair]:
    """Enumerate asymmetry before filtering by available sentences."""
    return [
        p
        for (a, m), p in choices("near").items()
        if m == "dir"
        and p.shared >= 6
        and 10 * p.shared >= 9 * p.left
        and 2 * p.shared <= p.right
        and a in held("dev")
        and p.b in held("dev")
    ]


def prior(stages: tuple[str, ...]) -> set[str]:
    """Read only identifiers, never judgments."""
    return {r["id"] for s in stages for r in table(HERE / f"{s}.tsv")} | set(
        (HERE / "controls.txt").read_text().splitlines()
    )


def main() -> None:
    """Create paired uses and the two-way census."""
    rows = []
    shown: dict[str, str] = {}
    universe = pool()
    print("eligible", len(universe))
    for a in universe[:SIZE]:
        u = held("dev")[a][0]
        for rep in REPS:
            for mode in MODES:
                rows.append(
                    record(rep + "-" + mode, "dev", u, choices(rep)[(a, mode)], shown)
                )
        rows.append(record("control", "dev", u, control(a), shown))
    for p in directions():
        f = next((u for u in held("dev")[p.a] if novelty(u, p.b) != "seen"), None)
        r = next((u for u in held("dev")[p.b] if novelty(u, p.a) != "seen"), None)
        if f and r:
            rows.extend(
                (
                    record("forward", "dev", f, p, shown),
                    record(
                        "reverse",
                        "dev",
                        r,
                        Pair(p.b, p.a, p.right, p.left, p.shared),
                        shown,
                    ),
                )
            )
    for k in prior(("first",)):
        shown.pop(k, None)
    save("pairs", rows, shown, 12)


if __name__ == "__main__":
    main()
