"""Compare the same offers and reverse the roles with matched book counts."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.bridges.further.discover import WORK, local
from ai.training.bridges.further.joint.align import MAINS, PANELS, load
from ai.training.bridges.further.joint.confirm import records
from ai.training.bridges.further.joint.propose import trials
from ai.training.bridges.further.joint.reading import items, ratings
from ai.training.bridges.probe import Evidence
from ai.training.bridges.tables import PG
from ai.training.completion.index import Index

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.bridges.further.joint.propose import Trial
    from ai.training.bridges.probe import Records
    from ai.training.bridges.propose import Offer
    from ai.training.bridges.sets import Pair

type Results = dict[str, list[Result]]


class Result(NamedTuple):
    """Keep each trial intact even if the word cannot offer a new position."""

    trial: Trial
    count: int
    first: int
    second: int
    both: int

    def margin(self) -> int:
        """Count successes added by choosing the proposed candidate."""
        return self.first - self.second


def score(t: Trial, observed: Iterable[tuple[bool, bool]]) -> Result:
    """Record ambiguous and empty decisions alongside unique confirmations."""
    pairs = Counter(observed)
    both = pairs[(True, True)]
    return Result(
        t, pairs.total(), pairs[(True, False)] + both, pairs[(False, True)] + both, both
    )


def matched(t: Trial, sign: int) -> Iterator[tuple[Offer, Offer]]:
    """Give both candidates the same supply of positions at each book count."""
    left: dict[int, list[Offer]] = defaultdict(list)
    right: dict[int, list[Offer]] = defaultdict(list)
    for r in t.offers:
        if r.sign == sign and r.donor in {1, 2}:
            side = left if r.donor == 1 else right
            side[r.books].append(r)
    for k in sorted(left.keys() & right.keys(), reverse=True):
        yield from zip(left[k], right[k], strict=False)


def seen(w: str, r: Offer, evidence: Records) -> bool:
    """Require two later books with the offered position."""
    return evidence.get((w, r.word, r.sign), Evidence()).books >= 2


def forward(t: Trial, evidence: Records, sign: int) -> Result:
    """Use identical offers from the single anchor word."""
    _, y, z = t.case.words
    return score(
        t,
        (
            (seen(y, r, evidence), seen(z, r, evidence))
            for r in t.offers
            if r.sign == sign and r.donor == 0
        ),
    )


def reverse(t: Trial, evidence: Records, sign: int) -> Result:
    """Hold recipient exposure fixed and match donor support exactly."""
    x = t.case.words[0]
    return score(
        t, ((seen(x, a, evidence), seen(x, b, evidence)) for a, b in matched(t, sign))
    )


def frames(t: Trial, links: set[Pair]) -> Result:
    """Look for direct new evidence from a narrow position in D."""
    x, y, z = t.case.words
    return score(
        t, [((min(x, y), max(x, y)) in links, (min(x, z), max(x, z)) in links)]
    )


def placements(tests: list[Trial], ev: Records, links: set[Pair]) -> Results:
    """Separate the two directions and the direct D check."""
    return {
        "following": [forward(t, ev, 1) for t in tests],
        "preceding": [forward(t, ev, -1) for t in tests],
        "reverse_following": [reverse(t, ev, 1) for t in tests],
        "reverse_preceding": [reverse(t, ev, -1) for t in tests],
        "direct": [frames(t, links) for t in tests],
    }


def judgments(panel: str, tests: list[Trial]) -> Results:
    """Require both readers to accept the two marked uses."""
    votes = ratings()
    metrics: dict[str, set[tuple[int, int]]] = {
        k: set() for k in ("visible", "SC", "S", "O", "Y", "lower", "lower_SC")
    }
    for item in items(panel):
        i = item.group
        col = item.edge[1]
        words = tests[i].case.words
        y, z = votes[item.label()]
        marked = [
            next(w for w in text.split() if w.casefold() == f"[{words[k]}]")
            for text, k in zip((item.a, item.b), item.edge, strict=True)
        ]
        metrics["visible"].add((i, col))
        for kind in ("SC", "S", "O"):
            if y[0] in kind and z[0] in kind:
                metrics[kind].add((i, col))
        if y[1] == z[1] == "Y":
            metrics["Y"].add((i, col))
        if all(w[1].islower() for w in marked):
            metrics["lower"].add((i, col))
            if (i, col) in metrics["SC"]:
                metrics["lower_SC"].add((i, col))
        if (i, col) in metrics["SC"]:
            print("close", panel, i, col, y, z, *words)
    return {
        kind: [
            score(t, [((i, 1) in accepted, (i, 2) in accepted)])
            for i, t in enumerate(tests)
        ]
        for kind, accepted in metrics.items()
    }


def show(rows: list[Result]) -> str:
    """Compare matched exposures and split credit evenly on ties."""
    counts: Counter[str] = Counter()
    controls: dict[str, int] = defaultdict(int)
    for row in rows:
        counts["groups"] += 1
        counts["attempts"] += row.count
        counts["both"] += row.both
        delta = row.margin()
        if row.count:
            counts["active"] += 1
            counts["wins" if delta > 0 else "losses" if delta < 0 else "ties"] += 1
        for name, preference in row.trial.votes.items():
            controls[name] += row.first + row.second + preference * delta
    header = " ".join(f"{key}={n}" for key, n in counts.items())
    totals = " ".join(f"{key}={n / 2:g}" for key, n in controls.items())
    return f"{header} {totals}"


def panels(*, readings: bool) -> Iterator[tuple[str, Results]]:
    """Keep strict selections separate from the two main comparisons."""
    tests = trials()
    ev = records()
    terms = {w for t in tests for w in t.words}
    direct = local(WORK / "d100.narrow", Index(PG / "index"), terms)
    for name in PANELS:
        rows = [tests[t] for t in load(name)]
        result = placements(rows, ev, direct)
        if readings and name in MAINS:
            result.update(judgments(name, rows))
        yield name, result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--positions-only", action="store_true")
    args = parser.parse_args()
    for group, outcomes in panels(readings=not args.positions_only):
        for test, counts in outcomes.items():
            print(group, test, show(counts))
