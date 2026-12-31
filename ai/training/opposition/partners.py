"""Align the right edges of Masses around the discovered pair of midpoints."""

from __future__ import annotations

from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from typing import TYPE_CHECKING

from ai.training.opposition.run import HERE, Evidence, rows

if TYPE_CHECKING:
    from collections.abc import Iterable

    from ai.training.opposition.run import Pair, Triple

type Additions = dict[str, dict[str, set[bool]]]


def additions(pair: Pair, data: Iterable[Triple]) -> Additions:
    """Map extra initial letters to bases and observed shorter-first decisions."""
    result: Additions = defaultdict(dict)
    for x, m, y in data:
        if m not in pair:
            continue
        base, longer = sorted((x, y), key=len)
        if len(base) >= 3 and base != longer and longer.endswith(base):
            prefix = longer[: -len(base)]
            result[prefix].setdefault(base, set()).add(x == base)
    return result


def audit(train: Additions, novel: list[Pair], held: Additions) -> None:
    """Check the independent judgments against the deterministic comparison set."""
    top = min(train, key=lambda p: (-len(train[p]), p))
    cases = [(w, p + w) for p, w in novel if p == top]
    others = [
        (w, p + w) for p, w in novel if p in train and p != top and len(p) == len(top)
    ]
    others.sort(key=lambda t: sha256("/".join(t).encode()).digest())
    controls = others[: len(cases)]
    ratings: dict[Pair, str] = {}
    for row in (HERE / "judgments.tsv").read_text().splitlines():
        x, y, a, b = row.split()
        ratings[(x, y)] = a + b
    if ratings.keys() != set(cases + controls):
        raise ValueError("Judged pairs differ from those selected by Mass")
    print("Most bases", top, len(train[top]), "control pool", len(others))
    print(
        "Training order",
        Counter(sum(1 if i else -1 for i in s) for s in train[top].values()),
    )
    for name, selection in [("new", cases), ("other", controls)]:
        print(name, Counter(ratings[t] for t in selection))
        orders = [held[y[: -len(x)]][x] for x, y in selection]
        print("Order", Counter(sum(1 if i else -1 for i in s) for s in orders))


def shared_start(x: str, y: str) -> int:
    """Count consecutive shared letters from the start."""
    for i, (a, b) in enumerate(zip(x, y, strict=False)):
        if a != b:
            return i
    return min(len(x), len(y))


def scores(
    base: str, others: dict[str, set[bool]], evidence: Evidence, *, known: bool
) -> dict[str, tuple[int | Fraction, ...]]:
    """Use distinct aligned bases as analogues for this initial addition."""
    letters = 0
    overlap = Fraction()
    for other in others:
        if base == other:
            continue
        letters = max(
            letters, shared_start(base, other), shared_start(base[::-1], other[::-1])
        )
        overlap = max(overlap, evidence.overlap(base, other))
    n = len(others)
    return {
        "support": (n,),
        "known": (known, n),
        "letters": (known, letters, n),
        "flanks": (known, overlap, n),
        "both": (known, letters, overlap, n),
        "no lookup": (letters, overlap, n),
    }


def predictions(
    w: str, train: Additions, vocab: set[str], evidence: Evidence
) -> dict[str, list[str]]:
    """Return all first-place additions for each ordering of the evidence."""
    ranks = {
        p: scores(w, group, evidence, known=p + w in vocab)
        for p, group in train.items()
    }
    result: dict[str, list[str]] = {}
    for name in next(iter(ranks.values())):
        best = max(s[name] for s in ranks.values())
        result[name] = [p for p, s in ranks.items() if s[name] == best]
    return result


def study(pair: Pair, seen: Counter[Triple], held: set[Triple]) -> None:
    """Recover the longer Mass from the shorter one in previously unseen pairs."""
    train = additions(pair, seen)
    test = additions(pair, held)
    novel = sorted((p, w) for p in test for w in test[p] if w not in train.get(p, {}))
    audit(train, novel, test)
    focus = {w for g in train.values() for w in g} | {w for _, w in novel}
    evidence = Evidence()
    vocab: set[str] = set()
    for doc, row in rows(["wiki"]):
        if int(doc.removeprefix("train")) % 2 == 0:
            vocab.update(row)
            evidence.observe(doc, row, focus)
    totals: Counter[Pair] = Counter()
    hits: dict[Pair, dict[str, float]] = defaultdict(lambda: defaultdict(float))
    examples: Counter[bool] = Counter()
    for answer, w in novel:
        choices = predictions(w, train, vocab, evidence)
        split = (
            "reserved" if int.from_bytes(sha256(w.encode()).digest()) % 2 else "design"
        )
        status = "known target" if answer + w in vocab else "unseen target"
        for group in ("all", status):
            key = split, group
            totals[key] += 1
            hits[key]["possible"] += int(answer in train)
            for name, winners in choices.items():
                hits[key][name] += (answer in winners) / len(winners)
        best = choices["both"]
        if status == "unseen target" and split == "reserved" and len(best) == 1:
            correct = answer in best
            if examples[correct] < 5:
                examples[correct] += 1
                print("Base, proposed, observed", w, best[0] + w, answer + w)
    print("Training additions", len(train))
    for key in sorted(totals):
        print(*key, totals[key], dict(hits[key]))
