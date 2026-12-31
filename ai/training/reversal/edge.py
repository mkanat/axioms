"""Test which Masses can immediately follow an exchange in either order."""

from __future__ import annotations

from collections import Counter, defaultdict
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.reversal.discover import ROOT, SPLITS, read, rows
from ai.training.reversal.panel import blind, digest, grade, sentence
from ai.training.reversal.run import attest, sources

if TYPE_CHECKING:
    from ai.training.reversal.discover import Rule
    from ai.training.reversal.panel import Sentence
    from ai.training.reversal.run import Shift, Words

JUDGMENTS = Path(__file__).with_suffix(".tsv")
LIMIT = 144


def edges(rule: Rule, common: set[str], path: Path = SPLITS[0]) -> dict[str, set[str]]:
    """Count positions to the right of the entire Collection in both orders."""
    forward: dict[tuple[str, Words], set[str]] = defaultdict(set)
    backward: dict[tuple[str, Words], set[str]] = defaultdict(set)
    for row in rows(path):
        for s, i, direct in sources(row, rule, common):
            if direct:
                j = i + len(s.original(rule))
                table = forward if s.forward else backward
                table[(s.x, s.y)].add(row[j] if j < len(row) else "")
    a = Counter(r for observations in forward.values() for r in observations)
    b = Counter(r for observations in backward.values() for r in observations)
    pairs = forward.keys() & backward.keys()
    shared = Counter(r for pair in pairs for r in forward[pair] & backward[pair])
    ordered = sorted(a.keys() & b.keys(), key=lambda r: (-min(a[r], b[r]), r))
    print("Common pairs", len(pairs), "right positions", len(shared))
    for r in ordered[:8]:
        print(r, a[r], b[r], shared[r])
    print("Other middle", rule.n, a[rule.n], b[rule.n], shared[rule.n])
    return {
        "Same pair": set(shared),
        "Any pair": set(ordered),
        "As common after": {r for r in a.keys() | b.keys() if b[r] >= a[r]},
        "Frequent": set(ordered[: len(shared)]),
        "Top two": set(ordered[:2]),
    }


def fresh(rule: Rule, common: set[str]) -> dict[Shift, Sentence]:
    """Reserve the official test articles and require four unseen phrases."""
    available: dict[Shift, Sentence] = {}
    documents: dict[Shift, str] = {}
    with (ROOT / "wiki/test.ids").open(encoding="utf-8") as ids:
        for doc, row in zip(ids, rows(ROOT / "wiki/test.txt"), strict=True):
            for s, i, direct in sources(row, rule, common):
                if not s.forward or not direct or s in available:
                    continue
                if found := sentence(row, i):
                    available[s] = found
                    documents[s] = doc.strip()
    phrases = {s: (s.original(rule), *s.alternatives(rule)) for s in available}
    wanted = {p for group in phrases.values() for p in group}
    known = set().union(*(attest(path, wanted, rule) for path in SPLITS))
    eligible = [s for s, group in phrases.items() if not any(p in known for p in group)]
    eligible.sort(key=lambda s: digest(" ".join((s.x, *s.y))))
    print("All", len(available), "unseen", len(eligible), flush=True)
    selected = {s: available[s] for s in eligible[:LIMIT]}
    counts = Counter(documents[s] for s in selected)
    print(
        "Articles", len(counts), "maximum per article", max(counts.values(), default=0)
    )
    return selected


def main() -> None:
    """Compare coverage and accepted rewrites after the blind review."""
    rule, common = read()
    selected = fresh(rule, common)
    labels = blind(
        rule,
        (
            (s, example, "new", {"exchange": s.alternatives(rule)[0]})
            for s, example in selected.items()
        ),
        "edge.tsv",
    )
    print(len(labels), "examples", flush=True)
    tests = edges(rule, common)
    if JUDGMENTS.exists():
        accepted = grade(labels, JUDGMENTS)
        after = {
            key: row[at + len(s.original(rule))]
            for key, (s, (row, at)) in zip(labels, selected.items(), strict=True)
        }
        for name, allowed in tests.items():
            kept = {key for key, r in after.items() if r in allowed}
            print(name, len(kept), len(kept & accepted))


if __name__ == "__main__":
    main()
