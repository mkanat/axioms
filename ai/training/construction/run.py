"""Try one request, or construct a blind evaluation of the fixed requests."""

from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.construction.engine import Evidence, Join
from ai.training.construction.interval import Intervals, exterior, interior
from ai.training.corpus.prepare import ROOT, number

if TYPE_CHECKING:
    from ai.training.construction.engine import Row
    from ai.training.construction.interval import Transfer

HERE = Path(__file__).parent
OUT = ROOT / "construction"


def explain(evidence: Evidence, request: Row, *, interval: bool) -> None:
    """Print the exact rows and positional comparisons responsible for one choice."""
    if interval:
        proposals = Intervals(evidence).choices(request)
        if not proposals:
            print("No eligible interval.")
        for rule, proposal in proposals.items():
            print(rule, proposal.text)
            for part in [proposal.frame, proposal.donor]:
                print(
                    evidence.sources[part.row],
                    part.i,
                    part.j,
                    *part.row[part.i : part.j + 1],
                )
            print("Exterior matches", exterior(proposal.frame, proposal.donor))
            print("Interior Mass and Mobility", *interior(evidence, proposal))
            print(
                "Longest borrowed run",
                evidence.longest(proposal.words),
                "of",
                len(proposal.words),
            )
        return
    picks = evidence.choices(request)
    if not picks:
        print("No eligible construction.")
        return
    pick = picks["mass"]
    print(pick.text)
    for source in [pick.first, pick.last]:
        print(
            source.source,
            *reversed(source.left),
            f"[{pick.pivot}]",
            *source.right,
            pick.stop,
        )
    for sign, sides in zip((-1, 1), pick.sides, strict=True):
        for k, (a, b) in enumerate(zip(*sides, strict=False), start=1):
            print(f"{sign * k:+3}", a, b, int(a == b), f"{evidence.compare(a, b):.4f}")
        print(f"Mass agreement {evidence.agreement(sides, exact=True):.4f}")
    print("Longest borrowed run", evidence.longest(pick.words), "of", len(pick.words))


def details(
    evidence: Evidence, request: str, pick: Join | Transfer
) -> tuple[str, int, int, str, str, int, str]:
    """Record the origins and novelty relative to all training rows."""
    if isinstance(pick, Join):
        origin = pick.pivot
        detail = sum(evidence.agreement(v, exact=True) > 0 for v in pick.sides)
        first, last = pick.first.source, pick.last.source
    else:
        gap = pick.frame
        detail = len(pick.donor.inside) - len(pick.frame.inside)
        origin = f"{gap.row[gap.i]} {gap.row[gap.j]}"
        first, last = evidence.sources[gap.row], evidence.sources[pick.donor.row]
    status = "-"
    if " " in request:
        a, b = request.split()
        distance = pick.words.index(b) - pick.words.index(a)
        status = "seen" if evidence.seen_offset(a, b, distance) else "new"
    return (
        origin,
        len(pick.words),
        evidence.longest(pick.words),
        first,
        last,
        detail,
        status,
    )


def survey(evidence: Evidence, *, interval: bool) -> None:
    """Hide policy, request and source. Show each distinct sentence exactly once."""
    results: dict[str, dict[str, Join | Transfer]] = {}
    ties: Counter[str] = Counter()
    suffix = "2" if interval else ""
    exchange = Intervals(evidence) if interval else None
    for line in (HERE / f"requests{suffix}.txt").read_text().splitlines():
        request = tuple(line.split())
        tied: set[str] = set()
        choices = evidence.choices(request, tied)
        if exchange:
            results[line] = {**exchange.choices(request, tied)}
            if "mass" in choices:
                results[line]["mass"] = choices["mass"]
        else:
            results[line] = {**choices}
        ties.update(method for method in results[line] if method in tied)
        if len(results[line]) < 4:
            print("Incomplete", line, *results[line])
    print("Requests with distinct tied choices", dict(ties))
    texts = {pick.text for picks in results.values() for pick in picks.values()}
    ids = {
        text: i
        for i, text in enumerate(
            sorted(texts, key=lambda text: number("judge/" + text)), 1
        )
    }
    OUT.mkdir(exist_ok=True, parents=True)
    with (OUT / f"blind{suffix}.tsv").open("w") as output:
        for text, i in ids.items():
            print(i, text, sep="\t", file=output)
    with (OUT / f"key{suffix}.tsv").open("w") as output:
        for request, picks in results.items():
            for method, pick in picks.items():
                print(
                    request,
                    method,
                    ids[pick.text],
                    *details(evidence, request, pick),
                    sep="\t",
                    file=output,
                )
    print(
        len(texts),
        "unique constructions for",
        sum(map(bool, results.values())),
        "of",
        len(results),
        "requests",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--interval", action="store_true")
    parser.add_argument("words", nargs="*")
    args = parser.parse_args()
    terms = tuple(w.casefold() for w in args.words)
    if not terms:
        survey(Evidence(), interval=args.interval)
    elif (
        len(terms) <= 2
        and len(set(terms)) == len(terms)
        and all(word.isalpha() for word in terms)
    ):
        explain(Evidence(), terms, interval=args.interval)
    else:
        parser.error(
            "Supply one or two distinct alphabetic words, or no arguments for the survey."
        )
