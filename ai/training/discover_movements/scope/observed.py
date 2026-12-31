"""Check retrospectively whether the nested movement helps on observed rewordings."""

from __future__ import annotations

from collections import Counter

from ai.training.discover_movements.replay import prepare
from ai.training.discover_movements.scope.derive import Nested


def run() -> None:
    """Reuse each original Tatoeba request with and without the visible opening."""
    _, cases = prepare("test")
    nested = Nested.collect(x.source for x in cases["insert"])
    for name in ("insert", "complete"):
        scores: Counter[str] = Counter()
        changed: Counter[str] = Counter()
        for q in cases[name]:
            results = nested.write(q.source, q.prefix)
            for method, v in results.items():
                scores[method] += v in q.expected
                changed[method] += v != results["base"]
        print(name, len(cases[name]), dict(scores))
        print(name, "changed", dict(changed))


if __name__ == "__main__":
    run()
