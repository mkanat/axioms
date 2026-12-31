"""Change the origin to the Collection immediately after a never-seen pair."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING

from ai.training.completion.index import Index
from ai.training.homographs.evidence import COMMON, Deck, frame
from ai.training.homographs.panel import OUTPUT, ROOT, occurrences
from ai.training.homographs.study import Choice, Evidence, Report

if TYPE_CHECKING:
    from ai.training.homographs.evidence import Frame

LIMIT = 10_000


def preceding(index: Index, right: list[int], exclude: set[int]) -> Counter[int]:
    """Use the longest visible right Collection with a permitted predecessor."""
    for width in range(min(3, len(right)), 0, -1):
        witnesses = index.witnesses(right[:width], width)
        size = min(len(witnesses), LIMIT)
        counts: Counter[int] = Counter()
        for j in range(size):
            pos = witnesses[j * len(witnesses) // size]
            w = index.text[pos - width]
            if w not in exclude and index.words[w].isalpha():
                counts[w] += 1
        if counts:
            return counts
    return Counter()


def propose(counts: Counter[int], near: Counter[int]) -> Choice:
    """Prefer observed neighbors of the name, then evidence from the right."""

    def key(w: int) -> tuple[bool, int, int]:
        return near[w] > 0, counts[w], near[w]

    best = max(map(key, counts), default=None)
    return Choice(frozenset(w for w in counts if key(w) == best))


def alternatives(e: Evidence, query: Frame, seen: set[int]) -> dict[str, Choice]:
    """Compare the same visible evidence with and without an explicit novelty request."""
    index = e.index
    right = [w for d, w in query if 2 <= d <= 4]
    side = e.align(query)["same"]
    a, b = e.local.a.unordered, e.local.b.unordered
    combined = a + b
    selected = a if side > 0 else b if side < 0 else combined
    swapped = b if side > 0 else a if side < 0 else combined
    evidence = {
        "right": Counter[int](),
        "all": e.pool.unordered,
        "pool": combined,
        "same": selected,
        "swap": swapped,
    }
    result: dict[str, Choice] = {}
    for label, exclude in [("free", set[int]()), ("new", seen)]:
        counts = preceding(index, right, exclude)
        result[label + "_possible"] = Choice(frozenset(counts))
        for method, near in evidence.items():
            result[f"{label}_{method}"] = propose(counts, near)
        rare = Counter({w: 1 for w in counts if index.frequency(w) < COMMON})
        result[label + "_rare"] = propose(counts, rare)
    return result


def run() -> None:
    """Score every unseen +1 adjacency in both splits, recording all choices."""
    index = Index(ROOT / "index")
    deck = Deck(index)
    data = {s: occurrences(s) for s in ("test", "dev")}
    reports = {s: Report() for s in data}
    log: list[str] = []
    for pair in data["test"]:
        e = Evidence(deck, pair)
        seen = {index.text[p + 1] for p in index.witnesses([e.mass], 1)}
        for split, rows in data.items():
            for u in rows[pair]:
                if not u.right or not u.right[0].isalpha():
                    continue
                answer = index.ids.get(u.right[0].casefold(), -1)
                if answer in seen:
                    continue
                query = frame(index.encode(u.left), [-1, *index.encode(u.right[1:])])
                predictions = alternatives(e, query, seen)
                credit = {
                    k: float(answer in v.words)
                    if k.endswith("_possible")
                    else v.credit(answer)
                    for k, v in predictions.items()
                }
                reports[split].add(pair.mass, credit)
                line = {
                    "split": split,
                    "name": pair.mass,
                    "key": u.key,
                    "answer": u.right[0],
                    **{
                        k: str(len(v.words))
                        if k.endswith("_possible")
                        else " ".join(sorted(index.words[w] for w in v.words))
                        for k, v in predictions.items()
                    },
                }
                if not log:
                    log.append("\t".join(line))
                log.append("\t".join(line.values()))
    OUTPUT.mkdir(exist_ok=True, parents=True)
    (OUTPUT / "shift.tsv").write_text("\n".join(log) + "\n", encoding="utf-8")
    for split, report in reports.items():
        report.show(split)


if __name__ == "__main__":
    run()
