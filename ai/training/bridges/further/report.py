"""Compare new local frames, later confirmation and blind readings separately."""

from __future__ import annotations

from collections import Counter, defaultdict
from fractions import Fraction
from statistics import median
from typing import TYPE_CHECKING, NamedTuple

from ai.training.bridges.compare import credit, partner
from ai.training.bridges.further.assess import items, ratings
from ai.training.bridges.further.confirm import records
from ai.training.bridges.further.discover import PANELS, WORK, disjoint, load, local
from ai.training.bridges.further.forecast import hypotheses, offers
from ai.training.bridges.further.prepare import SIZES, groups
from ai.training.bridges.probe import Evidence
from ai.training.bridges.sets import EDGES, ORDERS
from ai.training.bridges.tables import PG, SIGNS
from ai.training.completion.index import Index

if TYPE_CHECKING:
    from collections.abc import Iterable, Sequence

    from ai.training.bridges.further.discover import Group
    from ai.training.bridges.further.forecast import Assignments
    from ai.training.bridges.probe import Records
    from ai.training.bridges.propose import Offer
    from ai.training.bridges.sets import Link


class Trial(NamedTuple):
    """Keep offers in both directions in the same group."""

    group: Group
    methods: Assignments
    offers: list[Offer]

    def selected(self, sign: int, policy: str) -> list[Offer]:
        """Restrict the same offers for each of the three possible assignments."""
        chosen = [r for r in self.offers if r.sign == sign]
        if policy == "all":
            return chosen
        counts = Counter(r.donor for r in chosen)
        quota = min(counts[i] for i in range(4))
        if policy == "first":
            quota = min(quota, 1)
        return [r for r in chosen if r.rank <= quota]


def trials(size: int) -> dict[Group, Trial]:
    """Join frozen choices and offers by their global group number."""
    data: dict[int, list[Offer]] = defaultdict(list)
    for x in offers(size):
        data[x.group].append(x)
    return {
        g: Trial(g, m, data[n])
        for n, (g, m) in enumerate(zip(groups(), hypotheses(size), strict=True))
    }


class Score(NamedTuple):
    """Three complete assignments evaluated with the same opportunities."""

    methods: Assignments
    count: int
    hits: list[int]

    def value(self, method: str) -> Fraction:
        """Share credit over tied assignments."""
        return credit(self.methods[method], self.hits)

    def margin(self) -> Fraction:
        """Compare the selected assignment(s) with the remainder."""
        return self.value("original") - self.value("crossed")


def hits(
    t: Trial, evidence: Records, sign: int, policy: str = "equal", minimum: int = 2
) -> Score:
    """Retain every query, even if none of its three recipients was seen."""
    selected = t.selected(sign, policy)
    result = [0, 0, 0]
    for r in selected:
        for k in range(3):
            recipient = t.group.words[partner(k, r.donor)]
            obs = evidence.get((recipient, r.word, sign), Evidence())
            result[k] += obs.books >= minimum
    return Score(t.methods, len(selected), result)


def paired(t: Trial, evidence: dict[Link, bool]) -> Score:
    """Check a property of both original pairs against the four alternatives."""
    return Score(t.methods, 2, [sum(evidence.get(e, False) for e in p) for p in ORDERS])


def total(scores: Iterable[Score]) -> dict[str, Fraction]:
    """Retain the denominators, missing groups and all exact assignment ties."""
    result: dict[str, Fraction] = defaultdict(Fraction)
    for scoreset in scores:
        result["groups"] += 1
        result["active"] += int(scoreset.count > 0)
        result["n"] += scoreset.count
        for name in scoreset.methods:
            result[name] += scoreset.value(name)
        if scoreset.count:
            x = scoreset.margin()
            result["wins" if x > 0 else "losses" if x < 0 else "ties"] += 1
    return dict(result)


def show(scores: Iterable[Score]) -> str:
    """Round only after summing."""
    return " ".join(f"{k}={round(float(v), 2):g}" for k, v in total(scores).items())


def relation(t: Trial, labels: dict[Link, tuple[str, str]], kind: str) -> Score:
    """Require the same acceptance criterion from both blind readings."""
    col = 1 if kind == "Y" else 0
    return paired(
        t, {e: all(r[col] in kind for r in votes) for e, votes in labels.items()}
    )


def meaning(tests: dict[Group, Trial]) -> None:
    """Count a missing use as zero for all readings."""
    visible = items()
    votes = ratings(visible)
    labels: dict[int, dict[Link, tuple[str, str]]] = defaultdict(dict)
    for r in visible:
        labels[r.group][r.edge] = votes[r.label()]
    chosen = load("agree")
    for kind in ("S", "SC", "O", "Y", "SCOU"):
        print(
            kind,
            show(relation(tests[g], labels[i], kind) for i, g in enumerate(chosen)),
        )


def frames(tests: dict[Group, Trial]) -> None:
    """Use only D to check new literal evidence for the induced pair."""
    vocab = {w for g in tests for w in g.words}
    direct = local(WORK / "d100.narrow", Index(PG / "index"), vocab)
    for name in PANELS:
        scores = []
        for g in load(name):
            pairs = {
                (i, j): (min(g.words[i], g.words[j]), max(g.words[i], g.words[j]))
                in direct
                for i, j in EDGES
            }
            scores.append(paired(tests[g], pairs))
        print(name, "frames", show(scores))


def rate(values: Sequence[Score]) -> float:
    """Express the selected minus crossed advantage in percentage points."""
    return 100 * sum(float(z.margin()) for z in values) / sum(z.count for z in values)


def sensitivity(tests: dict[Group, Trial], evidence: Records, sign: int) -> None:
    """Check repeated parent groups and the order in which words are reserved."""
    pool = load("agree-all")
    panel = load("agree")
    scores = {g: hits(tests[g], evidence, sign) for g in pool}
    print(sign, "all agreements", show(scores.values()))
    count = Counter(n for g in panel for n in (g.row.first, g.row.second))
    print(sign, "original group frequencies", len(count), count.most_common(5))
    for k in (1, 5):
        avoid = {n for n, _ in count.most_common(k)}
        print(
            sign,
            "skip",
            k,
            show(scores[g] for g in panel if not {g.row.first, g.row.second} & avoid),
        )
    margins = []
    draws = []
    for seed in range(1, 101):
        sample = disjoint(pool, seed)
        draws.append(len(sample))
        margins.append(rate([scores[g] for g in sample]))
    print(
        sign,
        "other orders",
        min(draws),
        max(draws),
        sum(x > 0 for x in margins),
        sum(x == 0 for x in margins),
        min(margins),
        median(margins),
        max(margins),
    )


def report() -> None:
    """Keep the main comparison and the common confirmation block separate."""
    initial = trials(100)
    primary = records("e100")
    for name in PANELS:
        data = [initial[g] for g in load(name)]
        for d in reversed(SIGNS):
            print(
                name,
                d,
                "donors",
                sum(r.sign == d and r.rank == 1 for t in data for r in t.offers),
            )
            for policy in ("equal", "all", "first"):
                print(name, d, policy, show(hits(t, primary, d, policy) for t in data))
            print(name, d, "once", show(hits(t, primary, d, minimum=1) for t in data))
    for d in reversed(SIGNS):
        sensitivity(initial, primary, d)
    frames(initial)
    meaning(initial)
    final = records("e1000")
    for n in SIZES:
        measured = trials(n)
        for name in PANELS:
            data = [measured[g] for g in load(name)]
            for d in reversed(SIGNS):
                for policy in ("equal", "all"):
                    print(
                        "same end",
                        n,
                        name,
                        d,
                        policy,
                        show(hits(t, final, d, policy) for t in data),
                    )


if __name__ == "__main__":
    report()
