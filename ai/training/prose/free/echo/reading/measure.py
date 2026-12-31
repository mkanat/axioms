"""Count rescues, lost usable answers and judgments on the exact recurring six."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.free.echo.reading.design import (
    CHANGES,
    ORIGINAL,
    first_pair,
    shift,
)
from ai.training.prose.free.echo.reading.evidence import SOURCES
from ai.training.prose.free.echo.reading.packets import MARKED, REJECTED, WHOLE, extend
from ai.training.prose.free.echo.reading.ratings import PURPOSE
from ai.training.prose.free.metrics import cycle, repeated
from ai.training.prose.free.reading.material import LIMIT, OMITTED, Answer
from ai.training.prose.free.reading.measure import Tables, measures, reliability
from ai.training.prose.free.sample import GROUPS

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.free.echo.reading.evidence import Index
    from ai.training.prose.free.echo.reading.packets import Study
    from ai.training.prose.free.echo.reading.ratings import Readings
    from ai.training.prose.free.reading.design import Trial
    from ai.training.prose.free.reading.measure import Values
    from ai.training.prose.free.reading.ratings import Pair, Ratings

MAIN = (ORIGINAL, *CHANGES, "author")
MEASURES = (
    "usable",
    "specific",
    "supported",
    "flow",
    "compatible",
    "topic",
    "C_any",
    "U_any",
    "repeat_any",
    "repeat_both",
    "either",
    "reader_a",
    "reader_b",
    "End",
    "abstain",
    "six",
    "cycle",
)


class Reading(NamedTuple):
    """Preserve the grades and the contribution to each joint count."""

    answer: Answer
    grades: Pair
    purpose: Pair | None
    values: Values


class Article(NamedTuple):
    """Always pair changes on a single article."""

    trial: Trial
    main: dict[str, Reading]
    local: dict[str, Reading]

    def differs(self, a: str, b: str = ORIGINAL) -> bool:
        """Distinguish a changed stop, even where all words are the same."""
        return self.main[a].answer != self.main[b].answer


def evaluate(answer: Answer, grades: Pair, purpose: Pair | None) -> Reading:
    """Use the same main rubric as in the original free writing study."""
    values = measures(answer, grades)
    values.update(
        {
            "six": repeated(answer.words),
            "cycle": bool(cycle(answer.words)),
            "off_both": all(code[1] == "0" for code in grades),
            "purposeful": purpose == ("P", "P"),
            "defective": purpose == ("D", "D"),
            "unclear": purpose == ("U", "U"),
        }
    )
    return Reading(answer, grades, purpose, values)


def collect(out: Tables, study: Study, readings: Readings) -> dict[str, list[Article]]:
    """Count each assignment once, with no prose in the table."""
    cases: dict[str, list[Article]] = {}
    for panel in study.panels:
        group, sample = panel.name.split(".")
        cases[panel.name] = []
        out.add(
            "pools",
            {
                "group": group,
                "sample": sample,
                "openings": panel.available,
                "eligible": panel.eligible,
                "selected": len(panel.cases),
                "clear": sum(t.clean for t in panel.cases),
                "complete": sum(
                    OMITTED not in t.forms["author"].given for t in panel.cases
                ),
            },
        )
        for t in panel.cases:
            q = t.q
            article = Article(t, {}, {})
            for name, (given, answer) in t.forms.items():
                offsets = [WHOLE]
                if (
                    name in {ORIGINAL, "signed"}
                    and "signed" in t.forms
                    and t.forms["signed"] != t.forms[ORIGINAL]
                ):
                    offsets.append(
                        shift(t.forms[ORIGINAL].answer, t.forms["signed"].answer)
                    )
                for offset in offsets:
                    view = study.views[(panel.name, q.n, name, offset)]
                    grades = readings.main.judgments[view]
                    a = Answer(answer.words[offset:], answer.stop)
                    pair = first_pair(a.words) if offset == WHOLE else None
                    purpose = None
                    if pair is not None:
                        marked = study.views[(panel.name, q.n, name, MARKED)]
                        purpose = readings.focus.judgments[marked]
                    target = article.main if offset == WHOLE else article.local
                    target[name] = evaluate(a, grades, purpose)
                    out.add(
                        "readings",
                        {
                            "group": group,
                            "sample": sample,
                            "article": q.page,
                            "n": q.n,
                            "method": name,
                            "offset": offset,
                            "length": len(a.words),
                            "stop": a.stop,
                            "complete": int(
                                OMITTED not in extend(given, answer.words[:offset])
                            ),
                            "clear": int(t.clean),
                            "a": grades[0],
                            "b": grades[1],
                            "first": pair.first if pair else "-",
                            "second": pair.second if pair else "-",
                            "role_a": purpose[0] if purpose else "-",
                            "role_b": purpose[1] if purpose else "-",
                        },
                    )
            cases[panel.name].append(article)
    return cases


def purpose_reliability(out: Tables, focus: Ratings) -> None:
    """Keep the marked task separate from the ordinary continuation reading."""
    counts = Counter(focus.judgments.values())
    out.add(
        "agreement",
        {
            "axis": "purpose",
            "displays": len(focus.judgments),
            "agree": sum(counts[(m, m)] for m in PURPOSE),
        },
    )
    for a in PURPOSE:
        for b in PURPOSE:
            out.add(
                "confusion",
                {"axis": "purpose", "a": a, "b": b, "count": counts[(a, b)]},
            )
        checks = [grade for p, grade in focus.checks if p.mark == a]
        if checks:
            out.add(
                "checks",
                {
                    "axis": "purpose",
                    "mark": a,
                    "checks": len(checks),
                    "expected": checks.count(a),
                },
            )


def scores(
    out: Tables,
    group: str,
    sample: str,
    cases: list[Article],
    methods: tuple[str, ...],
) -> None:
    """Show the absolute counts behind each set of comparisons."""
    for name in methods:
        records = [(r.local if sample == "local" else r.main)[name] for r in cases]
        out.add(
            "scores",
            {
                "group": group,
                "sample": sample,
                "method": name,
                "articles": len(records),
                "words": sum(len(r.answer.words) for r in records),
                "full": sum(r.answer.stop == "limit" for r in records),
                **{
                    field: sum(r.values[field] for r in records)
                    for field in (*MEASURES, "off_both")
                },
            },
        )


def contrast(
    out: Tables,
    group: str,
    sample: str,
    cases: list[Article],
    methods: tuple[str, str],
) -> None:
    """Keep both directions of each paired judgment, including identical views."""
    a, b = methods
    records = [r.local if sample == "local" else r.main for r in cases]
    for field in MEASURES:
        counts = Counter((r[a].values[field], r[b].values[field]) for r in records)
        out.add(
            "paired",
            {
                "group": group,
                "sample": sample,
                "a": a,
                "b": b,
                "measure": field,
                "articles": len(records),
                "a_only": counts[(1, 0)],
                "b_only": counts[(0, 1)],
                "both": counts[(1, 1)],
                "neither": counts[(0, 0)],
            },
        )


def repairs(
    out: Tables, group: str, sample: str, cases: list[Article], name: str
) -> None:
    """Count what replaced a defect on which the original readers agreed."""
    records = [r.local if sample == "local" else r.main for r in cases]
    flagged = [
        (r[ORIGINAL], r[name]) for r in records if r[ORIGINAL].values["repeat_both"]
    ]
    cleared = [(a, b) for a, b in flagged if not b.values["repeat_any"]]
    out.add(
        "repairs",
        {
            "group": group,
            "sample": sample,
            "method": name,
            "articles": len(records),
            "flagged": len(flagged),
            "cleared": len(cleared),
            "still_both": sum(b.values["repeat_both"] for _, b in flagged),
            "usable": sum(b.values["usable"] for _, b in cleared),
            "specific": sum(b.values["specific"] for _, b in cleared),
            "supported": sum(b.values["supported"] for _, b in cleared),
            "bad_flow": sum(not b.values["flow"] for _, b in cleared),
            "lost_flow": sum(
                a.values["flow"] and not b.values["flow"] for a, b in cleared
            ),
            "off": sum(not b.values["compatible"] for _, b in cleared),
            "lost_connection": sum(
                a.values["compatible"] and not b.values["compatible"]
                for a, b in cleared
            ),
            "off_both": sum(b.values["off_both"] for _, b in cleared),
            "contradiction": sum(b.values["C_any"] for _, b in cleared),
            "unsupported": sum(b.values["U_any"] for _, b in cleared),
            "abstained": sum(b.values["abstain"] for _, b in cleared),
            "earlier_End": sum(
                b.values["End"] and len(b.answer.words) < len(a.answer.words)
                for a, b in cleared
            ),
            "both_36": sum(
                a.answer.stop == b.answer.stop == "limit" for a, b in cleared
            ),
            "usable_36": sum(
                b.values["usable"] and a.answer.stop == b.answer.stop == "limit"
                for a, b in cleared
            ),
        },
    )


def purposes(
    out: Tables,
    group: str,
    name: str,
    sample: str,
    replies: list[Reading],
) -> None:
    """Describe the first pair only, once per repeating answer in this pool."""
    rows = [r for r in replies if r.purpose is not None]
    out.add(
        "purpose",
        {
            "group": group,
            "method": name,
            "sample": sample,
            "replies": len(rows),
            "purposeful": sum(r.values["purposeful"] for r in rows),
            "defective": sum(r.values["defective"] for r in rows),
            "unclear": sum(r.values["unclear"] for r in rows),
            "any_P": sum(r.purpose is not None and "P" in r.purpose for r in rows),
            "any_D": sum(r.purpose is not None and "D" in r.purpose for r in rows),
            "usable": sum(r.values["usable"] for r in rows),
            "useful_usable": sum(
                r.values["purposeful"] and r.values["usable"] for r in rows
            ),
            "useful_flagged": sum(
                r.values["purposeful"] and r.values["repeat_any"] for r in rows
            ),
            "defect_flagged": sum(
                r.values["defective"] and r.values["repeat_both"] for r in rows
            ),
        },
    )


def retained(out: Tables, group: str, cases: list[Article], name: str) -> None:
    """Look for removal and loss of usability in the originally useful cases."""
    old = [r for r in cases if r.main[ORIGINAL].values["purposeful"]]
    removed = []
    for r in old:
        before = r.main[ORIGINAL].answer.words
        pair = first_pair(before)
        if pair is None:
            raise ValueError("Missing purposeful pair")
        if not pair.kept(before, r.main[name].answer.words):
            removed.append(r)
    out.add(
        "retained",
        {
            "group": group,
            "method": name,
            "articles": len(cases),
            "purposeful": len(old),
            "usable_before": sum(r.main[ORIGINAL].values["usable"] for r in old),
            "removed": len(removed),
            "removed_usable": sum(r.main[ORIGINAL].values["usable"] for r in removed),
            "removed_lost": sum(
                r.main[ORIGINAL].values["usable"] and not r.main[name].values["usable"]
                for r in removed
            ),
            "lost": sum(
                r.main[ORIGINAL].values["usable"] and not r.main[name].values["usable"]
                for r in old
            ),
            "gained": sum(
                not r.main[ORIGINAL].values["usable"] and r.main[name].values["usable"]
                for r in old
            ),
        },
    )


def comparisons(out: Tables, group: str, panels: dict[str, list[Article]]) -> None:
    """Keep all repeaters, the primary changes and the extra draw distinct."""
    repeats = panels[f"{group}.repeat"]
    other = panels[f"{group}.other"]
    changed = [r for r in repeats if r.differs("signed")]
    observed = [r for r in repeats if r.differs("observed")]
    authors = [
        r
        for r in (*repeats, *other, *panels[f"{group}.author"])
        if r.main["author"].purpose is not None
    ]
    scores(out, group, "repeat", repeats, MAIN)
    scores(out, group, "changed", changed, MAIN)
    scores(out, group, "local", changed, (ORIGINAL, "signed"))
    scores(out, group, "observed", observed, (ORIGINAL, "observed", "signed"))
    scores(out, group, "other", other, (ORIGINAL, "observed", "author"))
    scores(out, group, "authors", authors, ("author",))
    for name in (ORIGINAL, *CHANGES):
        purposes(out, group, name, "repeat", [r.main[name] for r in repeats])
    purposes(out, group, "author", "authors", [r.main["author"] for r in authors])
    purposes(out, group, "observed", "other", [r.main["observed"] for r in other])
    for name in CHANGES:
        repairs(out, group, "changed", changed, name)
        retained(out, group, repeats, name)
    for b in (ORIGINAL, "never", "literal", "observed"):
        contrast(out, group, "repeat", repeats, ("signed", b))
        contrast(out, group, "changed", changed, ("signed", b))
        distinct = [r for r in repeats if r.differs("signed", b)]
        contrast(out, group, "different", distinct, ("signed", b))
    for sample, cases in (("observed", observed), ("other", other)):
        contrast(out, group, sample, cases, ("observed", ORIGINAL))
        repairs(out, group, sample, cases, "observed")
    repairs(out, group, "local", changed, "signed")
    contrast(out, group, "local", changed, ("signed", ORIGINAL))
    for label, cases in (
        (
            "complete",
            [r for r in changed if OMITTED not in r.trial.forms[ORIGINAL].given],
        ),
        (
            "neither_author",
            [
                r
                for r in changed
                if r.differs(ORIGINAL, "author") and r.differs("signed", "author")
            ],
        ),
        (
            "both_36",
            [
                r
                for r in changed
                if all(
                    len(r.main[m].answer.words) == LIMIT for m in ("signed", ORIGINAL)
                )
            ],
        ),
    ):
        contrast(out, group, label, cases, ("signed", ORIGINAL))


def sources(out: Tables, cases: dict[str, list[Article]], index: Index) -> None:
    """Match the complete first-pair censuses by request, writer and positions."""
    records: dict[tuple[str, str, str], list[Reading]] = defaultdict(list)
    seen = set()
    for panel, articles in cases.items():
        group = panel.split(".")[0]
        for row in articles:
            for name in (ORIGINAL, "author"):
                if name not in row.main or row.main[name].purpose is None:
                    continue
                key = group, row.trial.q.n, name
                reply = row.main[name]
                pair, origin = index[key]
                if first_pair(reply.answer.words) != pair or key in seen:
                    raise ValueError(("Inconsistent first repeat", key))
                seen.add(key)
                records[(group, name, origin)].append(reply)
    if seen != index.keys():
        raise ValueError("Incomplete repeat census")
    for group in GROUPS:
        for name in (ORIGINAL, "author"):
            for origin in SOURCES.values():
                purposes(out, group, name, origin, records[(group, name, origin)])


def changes(
    out: Tables, study: Study, readings: Readings, cases: dict[str, list[Article]]
) -> None:
    """Relate the original rejected pair to the local decision and whole answer."""
    for group in GROUPS:
        panel = f"{group}.repeat"
        refused = []
        groups: dict[str, list[Article]] = defaultdict(list)
        for case in cases[panel]:
            if not case.local:
                continue
            n = case.trial.q.n
            event = study.changes[(panel, n)]
            view = study.views[(panel, n, ORIGINAL, REJECTED)]
            grades = readings.focus.judgments[view]
            original = case.main[ORIGINAL]
            refused.append(evaluate(original.answer, original.grades, grades))
            first = first_pair(original.answer.words) == event.pair
            role = grades[0] if grades[0] == grades[1] else "split"
            out.add(
                "changes",
                {
                    "group": group,
                    "n": n,
                    "offset": event.offset,
                    "first": event.pair.first,
                    "second": event.pair.second,
                    "earliest": int(first),
                    "old": event.old.via,
                    "new": event.new.via,
                    "sites": event.sites(),
                    "role_a": grades[0],
                    "role_b": grades[1],
                },
            )
            for label in (
                "earliest" if first else "later",
                "role_" + role,
                "sites_" + event.sites(),
                "via_" + event.old.via,
            ):
                groups[label].append(case)
        purposes(out, group, ORIGINAL, "rejected", refused)
        for label, rows in sorted(groups.items()):
            for window in ("local", "main"):
                pairs = [r.local if window == "local" else r.main for r in rows]
                record: dict[str, object] = {
                    "group": group,
                    "subset": label,
                    "window": window,
                    "articles": len(rows),
                }
                for key in ("flow", "compatible", "usable", "specific"):
                    old = [p[ORIGINAL].values[key] for p in pairs]
                    new = [p["signed"].values[key] for p in pairs]
                    record[key + "_before"] = sum(old)
                    record[key + "_after"] = sum(new)
                    record[key + "_lost"] = sum(
                        a > b for a, b in zip(old, new, strict=True)
                    )
                    record[key + "_gained"] = sum(
                        b > a for a, b in zip(old, new, strict=True)
                    )
                out.add("transitions", record)


def report(
    study: Study, readings: Readings, target: Path, index: Index | None = None
) -> None:
    """Publish only after both sets of double readings have been validated."""
    out = Tables()
    reliability(out, readings.main)
    purpose_reliability(out, readings.focus)
    cases = collect(out, study, readings)
    for group in GROUPS:
        comparisons(out, group, cases)
    changes(out, study, readings, cases)
    if index is not None:
        sources(out, cases, index)
    out.save(target)
