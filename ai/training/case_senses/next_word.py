"""Complete a two-word prefix without a supplied set of right neighbors."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ai.training.case_senses.observe import Use, Word


def choose(w: Word, left: str) -> dict[str, set[str]]:
    """Retain all first choices, including every tie."""
    lower = Counter(u.frame[1] for u in w.lower)
    upper = Counter(u.frame[1] for u in w.upper)
    pooled = lower + upper
    a = [u.frame[1] for u in w.lower if u.frame[0] == left]
    b = [u.frame[1] for u in w.upper if u.frame[0] == left]
    joint = Counter([*a, *b])
    preferred = lower if len(a) > len(b) else upper if len(b) > len(a) else pooled

    def winners(c: Counter[str]) -> set[str]:
        best = max(c.values())
        return {k for k, v in c.items() if v == best}

    leading = winners(joint or pooled)
    narrowed = Counter({k: preferred[k] for k in leading})
    return {
        "reachable": set(pooled),
        "pooled": winners(pooled),
        "joint": leading,
        "joint then pooled": winners(Counter({k: pooled[k] for k in leading})),
        "inferred": winners(preferred),
        "joint then inferred": winners(narrowed if joint else preferred),
        "lower": winners(lower),
        "upper": winners(upper),
    }


def complete(words: dict[str, Word], held: dict[str, list[Use]]) -> None:
    """Compute fractional credit after fixing the answers for each prefix."""
    totals: Counter[str] = Counter()
    credit: dict[str, dict[str, float]] = defaultdict(lambda: defaultdict(float))
    for text, uses in held.items():
        w = words[text.lower()]
        rows = {u.frame for u in w.lower + w.upper}
        for u in uses:
            left, right = u.frame
            options = choose(w, left)
            a, b = options.pop("lower"), options.pop("upper")
            options["given case"] = a if text.islower() else b
            for group in ["all", "seen" if u.frame in rows else "unseen"]:
                totals[group] += 1
                for method, pool in options.items():
                    credit[group][method] += (right in pool) / (
                        1 if method == "reachable" else len(pool)
                    )
    for label, total in totals.items():
        print(
            "Next word",
            label,
            total,
            *(f"{k} {v:.2f} {v / total:.2%}" for k, v in credit[label].items()),
        )
