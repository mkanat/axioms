"""Compare reciprocal and one-way expansion under equal cross-corpus support."""

from __future__ import annotations

from collections import defaultdict
from functools import cache
from hashlib import sha256
from typing import TYPE_CHECKING

from ai.training.substitution.audit import credit, read_ratings
from ai.training.substitution.run import OUTPUT, blind, key

if TYPE_CHECKING:
    from ai.training.substitution.expand import Evidence, Pair
    from ai.training.substitution.run import Request

type Panel = dict[str, list[tuple[Pair, Request]]]


def match(
    index: Evidence,
    pairs: list[Pair],
    examples: dict[str, list[Request]],
    initial: Panel,
    brown: set[tuple[str, ...]],
) -> Panel:
    """Pair new words of equal support and similar lead within a test corpus."""
    used = {q.words for items in initial.values() for _, q in items}
    taken = {p.word for items in initial.values() for p, _ in items}
    eligible = [p for p in pairs if p.word in examples and p.word not in taken]
    levels: dict[int, list[Pair]] = defaultdict(list)
    for p in eligible:
        levels[p.support].append(p)
        examples[p.word].sort(key=lambda q: sha256(q.marked().encode()).digest())

    @cache
    def reciprocal(p: Pair) -> bool:
        return p.reciprocal(index)

    result: Panel = {"reciprocal": [], "one-way": []}
    for p in eligible:
        if p.word in taken or not reciprocal(p):
            continue
        rivals = sorted(
            (
                r
                for r in levels[p.support]
                if r.word not in taken
                and max(p.lead, r.lead) <= 1.25 * min(p.lead, r.lead)
            ),
            key=lambda r: (abs(r.lead - p.lead), r.word),
        )
        matches = (
            (r, a, b)
            for r in rivals
            if not reciprocal(r)
            for a in examples[p.word]
            if a.words not in used
            for b in examples[r.word]
            if b.words not in used
            and a.words != b.words
            and (a.words in brown) == (b.words in brown)
        )
        chosen = next(matches, None)
        if chosen is not None:
            r, a, b = chosen
            result["reciprocal"].append((p, a))
            result["one-way"].append((r, b))
            used.update((a.words, b.words))
            taken.update((p.word, r.word))
            if len(result["reciprocal"]) == 24:
                break
    return result


def write(panel: Panel) -> None:
    """Shuffle the proposals together without disclosing which are reciprocal."""
    report = ["pair\tgroup\tmarked\tchoice\tsupport\tlead\toverlap\n"]
    for group, items in panel.items():
        for i, (p, q) in enumerate(items, start=1):
            report.append(
                f"{i}\t{group}\t{q.marked()}\t{p.phrase}\t{p.support}\t{p.lead:.6f}\t{p.score:.6f}\n"
            )
    blind(
        {(q, p.phrase) for items in panel.values() for p, q in items},
        "matched_blind.tsv",
    )
    (OUTPUT / "matched.tsv").write_text("".join(report), encoding="utf-8")


def score(panel: Panel) -> None:
    """Report both groups and compare within matched pairs."""
    ids = {g: [key(q, p.phrase) for p, q in items] for g, items in panel.items()}
    ratings = read_ratings(
        "matched_ratings.tsv", {uid for group in ids.values() for uid in group}
    )
    for group, items in ids.items():
        print(
            group,
            len(items),
            "grammar, coherence, gist",
            *credit([ratings[uid] for uid in items]),
        )
    outcomes = [
        (ratings[a] == "ee", ratings[b] == "ee")
        for a, b in zip(ids["reciprocal"], ids["one-way"], strict=True)
    ]
    print(
        "gist credited only to one side",
        outcomes.count((True, False)),
        outcomes.count((False, True)),
    )
