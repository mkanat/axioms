"""Measure supported information for the intended and the other paragraph."""

from __future__ import annotations

from collections import Counter
from itertools import combinations
from typing import TYPE_CHECKING

from ai.training.descriptions.checks.reading.draw import PUBLISHER
from ai.training.descriptions.checks.reading.identity.packets import ROLES
from ai.training.descriptions.checks.reading.score import tabulate, totals

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping, Sequence

    from ai.training.descriptions.checks.reading.identity.packets import Ticket
    from ai.training.descriptions.checks.reading.identity.ratings import (
        Decision,
        Item,
        Reading,
        Side,
    )
    from ai.training.descriptions.checks.reading.score import Counts


def directions(side: Side) -> Counts:
    """Score the same candidate for each role, preserving the End decision."""
    yes = side.grounded()
    return {
        "articles": 1,
        "complete": int(side.proposal.complete()),
        "blank": int(not side.proposal.text),
        "cut": int(side.proposal.state == "limit"),
        "own": int(yes),
        "own_only": int(side.unique()),
        "own_other_one": int(yes and side.other == 1),
        "own_other_both": int(yes and side.other == 2),
        "own_one": int(side.proposal.complete() and side.yes == 1),
        "opposite_only": int(
            side.proposal.complete() and not side.yes and side.other == 2
        ),
        "lexical": int(side.lexical()),
    }


def complete(d: Decision) -> bool:
    """Require two complete proposals to count a nontrivial difference."""
    return d.a.proposal.complete() and d.b.proposal.complete()


def whole(item: Item, method: str) -> Counts:
    """Give the number of pairs as denominator, counting each contrast once."""
    d = item.decisions[method]
    published = item.decisions[PUBLISHER]
    missing = complete(d) and not {s.proposal.text for s in d} & {
        s.proposal.text for s in published
    }
    success = d.attributed()
    lexical = d.lexical()
    positive = sum(side.margin > 0 for side in d)
    zero = complete(d) and positive == 0
    one = complete(d) and positive == 1
    tied = complete(d) and d.a.margin == d.b.margin == 0
    return {
        "pairs": 1,
        "complete": int(complete(d)),
        "same_text": int(complete(d) and d.a.proposal.text == d.b.proposal.text),
        "both_exact": int(d == published),
        "neither_text": int(missing),
        "both_own": int(d.a.grounded() and d.b.grounded()),
        "both_own_only": int(success),
        "exact_and_own_only": int(d == published and success),
        "neither_and_own_only": int(missing and success),
        "lexical": int(lexical),
        "readers_only": int(success and not lexical),
        "lexical_only": int(lexical and not success),
        "zero_positive": int(zero),
        "one_positive": int(one),
        "zero_positive_success": int(zero and success),
        "one_positive_success": int(one and success),
        "both_tied": int(tied),
        "tied_success": int(tied and success),
        "tied_neither": int(tied and missing),
        "tied_neither_success": int(tied and missing and success),
    }


def agreement(a: Reading, b: Reading) -> Counts:
    """Exclude repeated aliases and restore paragraph order before comparing."""
    return {
        "displays": 1,
        "form": int(a[0].form == b[0].form),
        "both_subject": int(
            all(x.subject == y.subject for x, y in zip(a, b, strict=True))
        ),
        "both_evidence": int(
            all(x.evidence == y.evidence for x, y in zip(a, b, strict=True))
        ),
        "both_acceptance": int(
            all(x.accept() == y.accept() for x, y in zip(a, b, strict=True))
        ),
        "opposite": int(
            a[0].accept() != a[1].accept()
            and a[0].accept() == b[1].accept()
            and a[1].accept() == b[0].accept()
        ),
        "agree_distinguish": int(
            a[0].accept() != a[1].accept()
            and a[0].accept() == b[0].accept()
            and a[1].accept() == b[1].accept()
        ),
        "all": int(a == b),
    }


def comparison(rows: Iterable[tuple[bool, bool, set[int]]], readers: int) -> Counts:
    """Measure both directions of each paired contrast, omitting whole pairs."""
    omit: Counter[int] = Counter()
    table: Counter[tuple[bool, bool]] = Counter()
    for first, second, judges in rows:
        table[(first, second)] += 1
        for j in judges:
            omit[j] += int(first) - int(second)
    left = table[(True, False)]
    right = table[(False, True)]
    net = left - right
    omit_net = [net - omit[j] for j in range(readers)] or [net]
    return {
        "pairs": table.total(),
        "both": table[(True, True)],
        "left_only": left,
        "right_only": right,
        "none": table[(False, False)],
        "net": net,
        "omit_min": min(omit_net),
        "omit_max": max(omit_net),
    }


def matched(items: Sequence[Item]) -> Iterable[tuple[str, list[tuple[Item, Item]]]]:
    """Compare the same position within the same published wording frame."""
    absent = {i.pair.words: i for i in items if i.pair.name == "absent"}
    trials = [(i, absent[i.pair.words]) for i in items if i.pair.name == "visible"]
    yield "all", trials

    def words(d: Item, a: Item) -> bool:
        return d.pair.contrast.frame() == a.pair.contrast.frame()

    def spans(d: Item, a: Item) -> bool:
        x, y = d.pair.contrast, a.pair.contrast
        return (x.left, x.right) == (y.left, y.right)

    yield "same_labels", [t for t in trials if words(*t)]
    yield "same_widths", [t for t in trials if spans(*t)]
    yield "both", [t for t in trials if words(*t) and spans(*t)]


def frames(items: Sequence[Item], readers: int) -> str:
    """Estimate differences on frames held across two different sets of subjects."""
    rows = []
    for subset, tests in matched(items):
        for method in ROLES:
            alternatives = (
                (
                    d.decisions[method].attributed(),
                    a.decisions[method].attributed(),
                    d.judges | a.judges,
                )
                for d, a in tests
            )
            rows.append((f"{subset}\t{method}", comparison(alternatives, readers)))
    return tabulate("subset\trole", rows)


def per_reader(r: Reading) -> Counts:
    """Show endorsements in display order as a check on selecting the first."""
    a, b = r
    return {
        "n": 1,
        "form": a.form,
        "first_only": int(a.accept() and not b.accept()),
        "second_only": int(b.accept() and not a.accept()),
        "both": int(a.accept() and b.accept()),
        "neither": int(not a.accept() and not b.accept()),
    }


def tables(
    items: Sequence[Item],
    groups: Sequence[Sequence[Ticket]],
    data: Mapping[str, Reading],
) -> dict[str, str]:
    """Publish aggregate counts without source text, candidates or article IDs."""
    answers = []
    methods = []
    methods_paired = []
    alignment = []
    for panel in ("visible", "absent", "additional"):
        rows = [i for i in items if i.pair.name == panel]
        if not rows:
            continue
        alignment.append(
            (
                panel,
                totals(agreement(a, b) for i in rows for a, b in i.ratings.values()),
            )
        )
        for method in ROLES:
            key = f"{panel}\t{method}"
            answers.append(
                (key, totals(directions(s) for i in rows for s in i.decisions[method]))
            )
            methods.append((key, totals(whole(i, method) for i in rows)))
        for x, y in combinations(ROLES, 2):
            contrasts = (
                (i.decisions[x].attributed(), i.decisions[y].attributed(), i.judges)
                for i in rows
            )
            methods_paired.append(
                (f"{panel}\t{x}\t{y}", comparison(contrasts, len(groups)))
            )
    readers = [
        (str(n), totals(per_reader(data[t.code]) for t in group))
        for n, group in enumerate(groups)
    ]
    return {
        "directions.tsv": tabulate("panel\trole", answers),
        "pairs.tsv": tabulate("panel\trole", methods),
        "comparisons.tsv": tabulate("panel\tleft\tright", methods_paired),
        "frames.tsv": frames(items, len(groups)),
        "agreement.tsv": tabulate("panel", alignment),
        "readers.tsv": tabulate("reader", readers),
    }
