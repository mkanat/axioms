"""Score controlled single changes and the search for admitted triples."""

from __future__ import annotations

import sys
from collections import Counter

from ai.training.mobility.transfer.single.outcomes import numbers, paired
from ai.training.mobility.transfer.single.review import collect

from .matched import design
from .place import HERE
from .score import export, rates, voted


def singles(panel: str) -> None:
    """Compare the same transfer within a book on opposite kinds of unseen sides."""
    data = voted(panel) if panel != "pooled" else voted("matched") + voted("extension")
    a, b = ([r for r in data if r["group"] == kind] for kind in ("A-only", "neither"))
    keys = ("doc", "a", "b", "other", "side")
    if len({x["doc"] for x in a}) != len(a) or any(
        any(x[k] != y[k] for k in keys) or x["row"] == y["row"]
        for x, y in zip(a, b, strict=True)
    ):
        raise ValueError("Mismatch")
    words = Counter(x["a"] for x in a)
    top, n = words.most_common(1)[0]
    print("Most common", top, n, len(words))
    out = []
    diff = []
    for key, group in [
        ("all", list(zip(a, b, strict=True))),
        ("omit", [(x, y) for x, y in zip(a, b, strict=True) if x["a"] != top]),
        ("left", [(x, y) for x, y in zip(a, b, strict=True) if x["side"] == "left"]),
        ("right", [(x, y) for x, y in zip(a, b, strict=True) if x["side"] == "right"]),
        (
            "one-per-pair",
            list({x["a"]: (x, y) for x, y in zip(a, b, strict=True)}.values()),
        ),
    ]:
        x = [r for r, _ in group]
        y = [r for _, r in group]
        out.extend([[key, "A-only", *rates(x)], [key, "neither", *rates(y)]])
        results = paired(x, y)
        discordant = int(results[2]) + int(results[3])
        critical, power = design(discordant)
        diff.append([key, *results, discordant, critical, round(power, 6)])
    export(
        panel + "-results",
        "sample condition n pass fail unsure both_fail rate both_pass docs words omit_low omit_high",
        out,
    )
    export(
        panel + "-changes",
        "sample n both lost gained neither net_pp discordant reject_at power",
        diff,
    )


def triples() -> None:
    """Compare all answers, abstentions, alternative choices and common books."""
    data = voted("search")
    first, other = (
        {r["doc"]: r for r in data if r["group"] == m} for m in ("first", "search")
    )
    if not other.keys() <= first.keys() or len(first) + len(other) != len(data):
        raise ValueError("Unmatched book")
    kept = {d: q for d, q in first.items() if q["admitted"] == "1"}
    if not all(q["id"] == other[d]["id"] for d, q in kept.items()):
        raise ValueError("Admitted choice changed")
    fallback = first | other
    out = []
    for label, group in (
        ("first", list(first.values())),
        ("kept", list(kept.values())),
        ("withheld", [r for d, r in first.items() if d not in kept]),
        ("without_alternative", [r for d, r in first.items() if d not in other]),
        ("searched", list(other.values())),
        ("matched_first", [first[d] for d in other]),
        ("different_first", [first[d] for d in other if d not in kept]),
        ("different_search", [other[d] for d in other if d not in kept]),
        ("fallback", list(fallback.values())),
    ):
        out.append([label, *numbers(group), sum(r["agreed"] == "PP" for r in group)])
    export("search-results", "sample n pass fail unsure both_fail rate both_pass", out)
    changes = []
    for label, group in [
        ("paired", other),
        ("changed", {d: r for d, r in other.items() if d not in kept}),
        ("fallback", fallback),
    ]:
        changes.append(
            [
                label,
                *paired([first[d] for d in group], list(group.values())),
                sum(first[d]["row"] == group[d]["row"] for d in group),
            ]
        )
    export(
        "search-changes",
        "sample n both lost gained neither net_pp same_paragraph",
        changes,
    )


if __name__ == "__main__":
    stage = sys.argv[1]
    if "collect" in sys.argv:
        collect(stage, HERE)
    if stage == "search":
        triples()
    else:
        singles(stage)
