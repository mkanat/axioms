"""Keep fluency, supported information, errors and direct wording matches separate."""

from __future__ import annotations

from collections import Counter
from itertools import combinations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping, Sequence

    from ai.training.descriptions.checks.reading.judgments import (
        Judgment,
        Trial,
        Verdict,
    )
    from ai.training.descriptions.checks.reading.packets import Ticket

type Counts = dict[str, int]


def count(v: Verdict, target: str) -> Counts:
    """Each indicator is counted at most once per role and page."""
    shown = bool(v.values)
    exact = v.proposal.complete() and v.proposal.text == target
    return {
        "pages": 1,
        "complete": int(v.proposal.complete()),
        "pass": int(v.proposal.state == "pass"),
        "limit": int(v.proposal.state == "limit"),
        "empty_end": int(v.proposal.state == "end" and not shown),
        "shown": int(shown),
        "exact": int(exact),
        "exact_strict": int(exact and v.strict()),
        "strict": int(v.strict()),
        "one_yes": int(v.yes() == 1),
        "form": int(shown and all(j.form for j in v.values)),
        "subject": int(shown and all(j.subject == 2 for j in v.values)),
        "evidence": int(shown and all(j.evidence == 2 for j in v.values)),
        "weak": int(any(j.subject == 1 for j in v.values)),
        "other": int(any(j.subject == 0 for j in v.values)),
        "unsupported": int(any(j.evidence == 1 for j in v.values)),
        "conflict": int(any(j.evidence == 0 for j in v.values)),
        "both_conflict": int(shown and all(j.evidence == 0 for j in v.values)),
    }


def totals(rows: Iterable[Counts]) -> Counts:
    """Keep all fixed fields, including columns of zeros."""
    c: Counter[str] = Counter()
    for row in rows:
        c.update(row)
    return dict(c)


def agreement(trials: Sequence[Trial]) -> Counts:
    """Each figure counts distinct displayed candidates even when methods agree."""

    def row(option: Verdict) -> Counts:
        a, b = option.values
        return {
            "shown": 1,
            "form": int(a.form == b.form),
            "subject": int(a.subject == b.subject),
            "evidence": int(a.evidence == b.evidence),
            "both_positive": int(a.accept() and b.accept()),
            "one_positive": int(a.accept() != b.accept()),
            "both_negative": int(not a.accept() and not b.accept()),
            "all": int(a == b),
            "opposite_evidence": int(abs(a.evidence - b.evidence) == 2),
        }

    return totals(row(v) for t in trials for v in t.distinct())


def compare(trials: Sequence[Trial], left: str, right: str, n: int) -> Counts:
    """Compare the same questions. Drop whole pages for reader sensitivity."""
    common = [t for t in trials if {left, right} <= t.options.keys()]
    scores = Counter(
        (t.options[left].strict(), t.options[right].strict()) for t in common
    )
    net = scores[(True, False)] - scores[(False, True)]
    remove: Counter[int] = Counter()
    for t in common:
        delta = int(t.options[left].strict()) - int(t.options[right].strict())
        for j in t.audience():
            remove[j] += delta
    leave = [net - remove[j] for j in range(n)] or [net]
    return {
        "pages": len(common),
        "same_text": sum(
            t.options[left].proposal.text == t.options[right].proposal.text
            for t in common
        ),
        "both_yes": scores[(True, True)],
        "left_only": scores[(True, False)],
        "right_only": scores[(False, True)],
        "both_no": scores[(False, False)],
        "net": net,
        "net_omit_min": min(leave),
        "net_omit_max": max(leave),
        "left_lenient": sum(bool(t.options[left].yes()) for t in common),
        "right_lenient": sum(bool(t.options[right].yes()) for t in common),
    }


def tabulate(headings: str, rows: Iterable[tuple[str, Counts]]) -> str:
    """Require each line of one report to have the same number of fields."""
    out: list[str] = []
    expected: tuple[str, ...] = ()
    for key, row in rows:
        if not row:
            continue
        if not out:
            expected = tuple(row)
            out.append(headings + "\t" + "\t".join(row))
        if tuple(row) != expected or key.count("\t") != headings.count("\t"):
            raise ValueError("Unequal report columns")
        out.append(key + "\t" + "\t".join(map(str, row.values())))
    return "".join(t + "\n" for t in out)


def panels(
    trials: Sequence[Trial],
    clear: set[int] | None = None,
    selected: set[int] | None = None,
) -> Iterable[tuple[str, list[Trial]]]:
    """Keep strata separate and show disagreements when neither writer was exact."""
    for group in dict.fromkeys(t.page.panel for t in trials):
        yield group, [t for t in trials if t.page.panel == group]
    if clear is not None:
        for group in ("ordinary", "changes", "novel"):
            yield (
                group + "_clear",
                [
                    t
                    for t in trials
                    if t.page.panel == group and t.page.article.index in clear
                ],
            )
    if selected is not None:
        yield (
            "ordinary_selected_novel",
            [
                t
                for t in trials
                if t.page.panel == "ordinary" and t.page.article.index in selected
            ],
        )
    changes = [t for t in trials if t.page.panel == "changes"]
    for tag in sorted({name for t in changes for name in t.page.tags}):
        yield "changes_" + tag, [t for t in changes if tag in t.page.tags]
    yield (
        "changes_neither_exact",
        [
            t
            for t in trials
            if t.page.panel == "changes"
            and all(
                t.options[k].proposal.text != t.page.article.label
                for k in ("repeated", "donor")
            )
        ],
    )

    yield (
        "ordinary_meaning_both",
        [
            t
            for t in trials
            if t.page.panel == "ordinary"
            and all(
                k in t.options and t.options[k].proposal.complete()
                for k in ("meaning", "meaning_raw")
            )
        ],
    )
    yield (
        "meaning_neither_exact",
        [
            t
            for t in trials
            if t.page.panel == "meaning"
            and all(
                t.options[k].proposal.text != t.page.article.label
                for k in ("meaning", "meaning_raw")
            )
        ],
    )


def reading(r: Judgment) -> Counts:
    """Show each reader's own distribution before imposing an End check."""
    return {
        "n": 1,
        "form": r.form,
        "subject": int(r.subject == 2),
        "evidence": int(r.evidence == 2),
        "conflict": int(r.evidence == 0),
        "positive": int(r.accept()),
    }


def tables(
    trials: Sequence[Trial],
    groups: Sequence[Sequence[Ticket]],
    judgments: Mapping[str, Judgment],
    clear: set[int] | None = None,
    selected: set[int] | None = None,
) -> dict[str, str]:
    """Return flat files with one line per comparison."""
    outcomes = []
    paired = []
    reliable = []
    for label, group in panels(trials, clear, selected):
        reliable.append((label, agreement(group)))
        methods = sorted({k for t in group for k in t.options})
        for method in methods:
            c = totals(
                count(t.options[method], t.page.article.label)
                for t in group
                if method in t.options
            )
            outcomes.append((f"{label}\t{method}", c))
        for x, y in combinations(methods, 2):
            paired.append((f"{label}\t{x}\t{y}", compare(group, x, y, len(groups))))
    readers = [
        (str(i), totals(reading(judgments[t.key]) for t in g))
        for i, g in enumerate(groups)
    ]
    return {
        "methods.tsv": tabulate("panel\trole", outcomes),
        "pairs.tsv": tabulate("panel\tleft\tright", paired),
        "agreement.tsv": tabulate("panel", reliable),
        "readers.tsv": tabulate("reader", readers),
    }
