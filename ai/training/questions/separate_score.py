"""Test both halves of each replacement and relocation on fixed initial words."""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from typing import TYPE_CHECKING

from ai.training.questions.audit import Lookup, normalized
from ai.training.questions.family_score import source
from ai.training.questions.panel import HERE
from ai.training.questions.run import Observations
from ai.training.questions.score import methods, metrics, scores

if TYPE_CHECKING:
    from ai.training.questions.score import Request

type Pair = tuple[Request, Request]


def arrange(cases: list[Request], book: Observations) -> dict[str, list[Pair]]:
    """Verify the one-word conditions and distinct reading blocks."""
    groups: dict[str, list[Pair]] = defaultdict(list)
    right = {q.row["component"]: q for q in cases if q.row["uid"].startswith("b-")}
    sides = {q.row["uid"]: i // 400 for i, q in enumerate(cases)}
    for q in cases:
        if q.row["uid"].startswith("b-"):
            continue
        r = right.pop(q.row["component"])
        if sides[q.row["uid"]] == sides[r.row["uid"]]:
            raise ValueError("Writers can see both sides")
        a, b = source(q), source(r)
        if a[:2] != b[:2] or len(a) != len(b):
            raise ValueError("Different openings or lengths")
        if q.row["uid"].startswith("a-author-"):
            if sorted(a) != sorted(b):
                raise ValueError("Mass changed on a relocation")
            groups["relocation"].append((q, r))
            groups[q.row["owner"]].append((q, r))
        else:
            if sum(x != y for x, y in zip(a, b, strict=True)) != 1:
                raise ValueError("Expected one substitution")
            label = "addition" if a[0] in book.ends | {book.add} else "movement"
            groups[label].append((q, r))
    if right:
        raise ValueError("Missing partner")
    return groups


def attainable(q: Request, *, old: bool = False) -> bool:
    """Check whether either spelling achieves the reference with this formation."""
    return (
        (q.matches("old_keep") or q.matches("old_swap"))
        if old
        else q.matches("keep") or q.matches("swap")
    )


def report(groups: dict[str, list[Pair]]) -> None:
    """Separate gains of the entire construction from choice at a single site."""
    individual = []
    paired = []
    for name, pairs in sorted(groups.items()):
        for side in (0, 1):
            items = [p[side] for p in pairs]
            original = {q.row["uid"] for q in items if q.matches("frozen")}
            possible = sum(attainable(q) for q in items)
            initial = sum(attainable(q, old=True) for q in items)
            for method in methods(items):
                individual.append(
                    {
                        "sample": name,
                        "side": "ab"[side],
                        "method": method,
                        **metrics(items, method, original),
                        "earlier_possible": initial,
                        "possible": possible,
                    }
                )
        both = [(a, b) for a, b in pairs if a.accepted and b.accepted]
        possible = sum(attainable(a) and attainable(b) for a, b in both)
        initial = sum(
            attainable(a, old=True) and attainable(b, old=True) for a, b in both
        )
        for method in methods([pairs[0][0]]):
            successful = sum(a.matches(method) and b.matches(method) for a, b in both)
            paired.append(
                {
                    "sample": name,
                    "method": method,
                    "pairs": len(pairs),
                    "agreed": len(both),
                    "a": sum(a.matches(method) for a, b in both),
                    "b": sum(b.matches(method) for a, b in both),
                    "both": successful,
                    "earlier_possible": initial,
                    "possible": possible,
                    "gained": sum(
                        a.matches(method)
                        and b.matches(method)
                        and not (a.matches("frozen") and b.matches("frozen"))
                        for a, b in both
                    ),
                    "lost": sum(
                        a.matches("frozen")
                        and b.matches("frozen")
                        and not (a.matches(method) and b.matches(method))
                        for a, b in both
                    ),
                }
            )
    for records, label in ((individual, "scores"), (paired, "pairs")):
        with (HERE / f"separate-{label}.tsv").open(
            "w", encoding="utf-8", newline=""
        ) as file:
            writer = csv.DictWriter(
                file, list(records[0]), delimiter="\t", lineterminator="\n"
            )
            writer.writeheader()
            writer.writerows(records)


def audit(groups: dict[str, list[Pair]]) -> None:
    """Check each new input against training text and previous writing prompts."""
    agreed = [(a, b) for a, b in groups["relocation"] if a.accepted and b.accepted]

    def rest(q: Request) -> list[str]:
        return [x for x in q.row["keep"].split() if x != "any"]

    same = [(a, b) for a, b in agreed if rest(a) == rest(b)]
    print(
        "Relocation, same surrounding order",
        len(same),
        "of",
        len(agreed),
        "both exact",
        sum(a.matches("realigned") and b.matches("realigned") for a, b in same),
    )
    prior = {
        normalized(q.row["source"])
        for name in (
            "test",
            "challenge",
            "revision",
            "fresh",
            "family",
            "repeat",
            "transfer",
            "dev",
        )
        for q in scores(name)
    }
    targets = ("movement", "addition", "relocation")
    seen = Lookup()
    query = set()
    for key in targets:
        for pair in groups[key]:
            for q in pair:
                src = normalized(q.row["source"])
                if src in query:
                    raise ValueError("Repeated input")
                query.add(src)
                seen.add(src)
                seen.add(normalized(q.row["realigned"]))
    print(len(query), "input overlap with earlier panels", len(query & prior))
    seen.scan()
    for key in targets:
        rows = [q for pair in groups[key] for q in pair]

        def number(
            method: str, values: set[tuple[str, ...]], items: list[Request]
        ) -> int:
            return sum(normalized(q.row[method]) in values for q in items)

        hits = [q for q in rows if q.matches("realigned")]
        print(
            key,
            "sources full",
            number("source", seen.full, rows),
            "contained",
            number("source", seen.contained, rows),
            "near",
            number("source", seen.near, rows),
            "exact",
            len(hits),
            "contained",
            number("realigned", seen.contained, hits),
            "near",
            number("realigned", seen.near, hits),
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit", action="store_true")
    args = parser.parse_args()
    sections = arrange(scores("separate"), Observations("full"))
    report(sections)
    if args.audit:
        audit(sections)
