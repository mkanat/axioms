"""Join two different kinds of witnessed relationships to the same proposed uses."""

from __future__ import annotations

from collections import Counter, defaultdict
from itertools import combinations, product
from typing import TYPE_CHECKING, NamedTuple

from ai.training.bridges.compare import Experiment, edge, partner
from ai.training.bridges.frames import OUT
from ai.training.bridges.meaning import collect
from ai.training.bridges.readings import displays, read_grades
from ai.training.bridges.rewrite import readings, sample
from ai.training.bridges.sets import EDGES, ORDERS, read
from ai.training.bridges.skeptical import select
from ai.training.bridges.tables import PG, Cells
from ai.training.completion.index import Index

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.bridges.compare import Test
    from ai.training.bridges.meaning import Decisions
    from ai.training.bridges.sets import Words
    from ai.training.lexicon.observations.labels import Labels


def category(labels: Labels, g: Words, i: int, j: int) -> str:
    """Separate the two affirmative labels. Others lack at least these links."""
    m = labels.marks(g.words[i], g.words[j])
    if m.both:
        return "both"
    if m.synonym:
        return "syn"
    if m.antonym:
        return "ant"
    return "unmarked"


class Judgments(NamedTuple):
    """The original usage and the separately judged new usage in a book."""

    first: Decisions
    second: Decisions
    strict: Decisions


def judgments() -> Judgments:
    """Validate the identity of every displayed utterance and book passage."""
    texts = readings(sample())
    later = select(texts)
    marks = read_grades(later, "strict")
    strict: Decisions = defaultdict(dict)
    for d in later:
        strict[d.group][d.edge] = marks[d.label()]
    return Judgments(collect(list(displays()), "uses"), collect(texts, "books"), strict)


def uses(labels: Labels, data: Judgments) -> None:
    """Count same and opposing assertions in the earlier blinded comparisons."""
    outcomes: defaultdict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    for index, g in enumerate(read()):
        for i, j in EDGES:
            part = "chosen" if (i, j) in ORDERS[g.winner] else "other"
            a = outcomes[(part, category(labels, g, i, j))]
            grade = data.first[index][(i, j)]
            a["pairs"] += 1
            a["A_same"] += grade == ("S", "S")
            a["A_opposed"] += grade == ("O", "O")
            for side in ((i, j), (j, i)):
                later = data.second.get(index, {}).get(side)
                if later:
                    a["B_pairs"] += 1
                    a["B_opposed"] += later == ("O", "O")
                    if later == ("S", "S"):
                        a["B_same"] += 1
                        a["B_strict"] += data.strict[index][side] == ("S", "S")
    fields = [
        "pairs",
        "A_same",
        "A_opposed",
        "B_pairs",
        "B_same",
        "B_opposed",
        "B_strict",
    ]
    print("part", "category", *fields, sep="\t")
    for key, bucket in sorted(outcomes.items()):
        print(*key, *(bucket[k] for k in fields), sep="\t")


class Alternative(NamedTuple):
    """One donor and recipient, with their exact original opportunities."""

    category: str
    recipient_band: int
    attempts: int
    hits: int
    chosen: bool


def offers(
    labels: Labels, t: Test, totals: dict[str, int]
) -> Iterator[list[Alternative]]:
    """Check all three potential recipients on the same offers from one donor."""
    for i in range(4):
        items = [c for c in t.later if c.case.donor == i]
        if not items:
            continue
        group = []
        for k in range(3):
            j = partner(k, i)
            target = t.group.words[j]
            group.append(
                Alternative(
                    category(labels, t.group, *edge(i, j)),
                    totals[target].bit_length(),
                    len(items),
                    sum(c.seen[k].books >= 2 for c in items),
                    k == t.group.winner,
                )
            )
        yield group


def paired(
    group: list[Alternative], *, matched: bool
) -> Iterator[tuple[str, str, int, int, int]]:
    """Match within donor, averaging alternative recipients only after matching."""
    for x, y in combinations(("syn", "ant", "both", "unmarked"), 2):
        choices = [
            (a.hits, b.hits)
            for a, b in product(group, group)
            if a.category == x
            and b.category == y
            and (not matched or a.recipient_band == b.recipient_band)
        ]
        if choices:
            # At most two possible pairs, since there are only three recipients.
            if len(choices) > 2:
                raise ValueError("More than three recipients")
            a2 = sum(a for a, _ in choices) * 2 // len(choices)
            b2 = sum(b for _, b in choices) * 2 // len(choices)
            yield x, y, group[0].attempts, a2, b2


def count(labels: Labels, tests: list[Test], totals: dict[str, int], sign: int) -> None:
    """Count opportunities and gains for both categories, holding each donor fixed."""
    direct: defaultdict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    comparisons: defaultdict[tuple[str, str, str], Counter[str]] = defaultdict(Counter)
    for t in tests:
        for group in offers(labels, t, totals):
            for a in group:
                d = direct[("chosen" if a.chosen else "other", a.category)]
                d["pairs"] += 1
                d["positions"] += a.attempts
                d["hits"] += a.hits
            for same in (False, True):
                for x, y, n, a2, b2 in paired(group, matched=same):
                    d = comparisons[("band" if same else "donor", x, y)]
                    d["pairs"] += 1
                    d["positions"] += n
                    d["first"] += a2
                    d["second"] += b2
                    d["win" if a2 > b2 else "loss" if a2 < b2 else "tie"] += 1
    for (part, category_name), d in sorted(direct.items()):
        print(
            sign,
            part,
            category_name,
            "-",
            d["pairs"],
            d["positions"],
            d["hits"],
            "-",
            "-",
            "-",
            "-",
            sep="\t",
        )
    for key, d in sorted(comparisons.items()):
        print(
            sign,
            *key,
            d["pairs"],
            d["positions"],
            d["first"] / 2,
            d["second"] / 2,
            d["win"],
            d["tie"],
            d["loss"],
            sep="\t",
        )


def placements(labels: Labels) -> None:
    """Use published assignments and all three independently checked book ledgers."""
    totals = Cells(OUT, "b", Index(PG / "index")).totals
    exp = Experiment.open()
    print(
        "sign",
        "view",
        "first",
        "second",
        "donors",
        "positions",
        "first_yes",
        "second_yes",
        "wins",
        "ties",
        "losses",
        sep="\t",
    )
    for sign in (1, -1):
        count(labels, exp.trials("main", sign), totals, sign)
