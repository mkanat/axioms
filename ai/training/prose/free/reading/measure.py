"""Describe reading quality separately from agreement with the hidden author."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.free.reading.material import LIMIT, OMITTED, SHORT
from ai.training.prose.free.reading.packets import WINDOWS
from ai.training.prose.free.reading.provenance import origins
from ai.training.prose.free.reading.ratings import SCALE

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.free.reading.design import Panel, Trial
    from ai.training.prose.free.reading.material import Answer
    from ai.training.prose.free.reading.packets import Book, Exposure
    from ai.training.prose.free.reading.ratings import Pair, Ratings

type Values = dict[str, int]
type Counts = dict[Exposure, Values]

CORE = ("usable", "specific", "supported")
MORE = ("flow", "topic", "repeat_any", "U_any", "C_any", "reader_a", "reader_b")
AXES = ("flow", "connection", "evidence", "repetition")


def acceptable(grade: str) -> bool:
    """Readability and compatibility leave open the truth of additional facts."""
    return grade[0] == "2" and grade[1] != "0" and grade[2] != "C" and grade[3] == "0"


def measures(a: Answer, pair: Pair) -> Values:
    """Count every opening, including abstentions and intentional immediate stops."""
    writes = a.stop != "abstain"
    left, right = (writes and acceptable(g) for g in pair)
    topic = all(g[1] == "2" for g in pair)
    usable = left and right
    specific = usable and topic and bool(a.words)
    evidence = [g[2] for g in pair]
    support = evidence.count("S") == 2
    return {
        "End": a.stop == "End",
        "bare": a.stop == "End" and not a.words,
        "abstain": not writes,
        "flow": all(g[0] == "2" for g in pair),
        "compatible": all(g[1] != "0" for g in pair),
        "topic": topic,
        "repeat_any": any(g[3] == "1" for g in pair),
        "repeat_both": all(g[3] == "1" for g in pair),
        "C_any": "C" in evidence,
        "C_both": evidence.count("C") == 2,
        "U_any": "U" in evidence,
        "U_both": evidence.count("U") == 2,
        "S_both": support,
        "N_both": evidence.count("N") == 2,
        "reader_a": left,
        "reader_b": right,
        "either": left or right,
        "usable": usable,
        "specific": specific,
        "supported": specific and support,
        "specific_U": specific and "U" in evidence,
        "bare_usable": usable and not a.words,
        "substantial": specific and len(a.words) >= SHORT + 1,
    }


class Tables:
    """Gather plain counts with explicit common denominators."""

    def __init__(self) -> None:
        """Start an in-memory collection of tidy tables."""
        self.headers: dict[str, tuple[str, ...]] = {}
        self.rows: dict[str, list[str]] = defaultdict(list)

    def add(self, file: str, entry: dict[str, object]) -> None:
        """Reject heterogeneous rows in the same table."""
        fields = tuple(entry)
        if self.headers.setdefault(file, fields) != fields:
            raise ValueError(("Changed table fields", file))
        self.rows[file].append("\t".join(map(str, entry.values())))

    def save(self, target: Path) -> None:
        """Write reproducible compact summaries."""
        target.mkdir(parents=True, exist_ok=True)
        for filename, fields in self.headers.items():
            header = "\t".join(fields)
            body = "\n".join(self.rows[filename])
            (target / f"{filename}.tsv").write_text(
                f"{header}\n{body}\n", encoding="ascii"
            )


def reliability(out: Tables, ratings: Ratings) -> None:
    """Count concordance once per distinct natural or substituted display."""
    pairs = list(ratings.judgments.values())
    out.add(
        "agreement",
        {
            "axis": "all",
            "displays": len(pairs),
            "agree": sum(a == b for a, b in pairs),
        },
    )
    for i, name in enumerate(AXES):
        counts = Counter((a[i], b[i]) for a, b in pairs)
        out.add(
            "agreement",
            {
                "axis": name,
                "displays": len(pairs),
                "agree": sum(a[i] == b[i] for a, b in pairs),
            },
        )
        for a in SCALE[i]:
            for b in SCALE[i]:
                out.add(
                    "confusion", {"axis": name, "a": a, "b": b, "count": counts[(a, b)]}
                )
            expected = [
                code
                for check, code in ratings.checks
                if check.axis == i and check.mark == a
            ]
            if expected:
                out.add(
                    "checks",
                    {
                        "axis": name,
                        "mark": a,
                        "checks": len(expected),
                        "expected": sum(g[i] == a for g in expected),
                    },
                )


def collect(out: Tables, book: Book, ratings: Ratings) -> Counts:
    """Retain the method and window of each display with its two unchanged readings."""
    values = {}
    for p in book.panels:
        out.add(
            "pools",
            {
                "panel": p.name,
                "available": p.available,
                "distinct": p.distinct,
                "eligible": p.eligible,
                "read": len(p.cases),
                "untrimmed": sum(
                    OMITTED not in next(iter(t.forms.values())).given for t in p.cases
                ),
                "clear_paragraph": sum(t.clean for t in p.cases),
            },
        )
        if p.name == "open":
            for i in range(SHORT + 1):
                out.add(
                    "matches",
                    {"suffix": i, "count": sum(t.depth == i for t in p.cases)},
                )
        for t in p.cases:
            for method, f in t.forms.items():
                for w in WINDOWS:
                    index = (p.name, t.q.n, method, w)
                    grades = ratings.judgments[book.views[index]]
                    a = f.answer.at(w)
                    values[index] = measures(a, grades)
                    out.add(
                        "readings",
                        {
                            "panel": p.name,
                            "article": t.q.page,
                            "n": t.q.n,
                            "method": method,
                            "window": w,
                            "length": len(a.words),
                            "stop": a.stop,
                            "clean": int(t.clean),
                            "full": int(OMITTED not in f.given),
                            "unique": int(t.unique),
                            "depth": t.depth,
                            "a": grades[0],
                            "b": grades[1],
                        },
                    )
    return values


def totals(out: Tables, p: Panel, values: Counts) -> None:
    """Give descriptive counts for each panel, method and horizon."""
    names = sorted({m for t in p.cases for m in t.forms})
    for m in names:
        trials = [t for t in p.cases if m in t.forms]
        for w in WINDOWS:
            records = [values[(p.name, t.q.n, m, w)] for t in trials]
            out.add(
                "scores",
                {
                    "panel": p.name,
                    "method": m,
                    "window": w,
                    "articles": len(trials),
                    **{field: sum(r[field] for r in records) for field in records[0]},
                },
            )
            if p.name != "cross":
                exact = [
                    t
                    for t in trials
                    if t.forms[m].answer.at(w) == t.forms["author"].answer.at(w)
                ]
                matched = [values[(p.name, t.q.n, m, w)] for t in exact]
                out.add(
                    "author",
                    {
                        "panel": p.name,
                        "method": m,
                        "window": w,
                        "articles": len(trials),
                        "exact": len(matched),
                        "exact_usable": sum(r["usable"] for r in matched),
                        "other_usable": sum(r["usable"] for r in records)
                        - sum(r["usable"] for r in matched),
                        "other_specific": sum(r["specific"] for r in records)
                        - sum(r["specific"] for r in matched),
                    },
                )
        for length in (0, SHORT + 1, LIMIT):
            kept = [t for t in trials if len(t.forms[m].answer.words) >= length]
            before = [t for t in kept if values[(p.name, t.q.n, m, SHORT)]["usable"]]
            later = [values[(p.name, t.q.n, m, LIMIT)] for t in before]
            out.add(
                "sustained",
                {
                    "panel": p.name,
                    "method": m,
                    "minimum": length,
                    "articles": len(kept),
                    "usable_6": len(before),
                    "usable_36": sum(
                        values[(p.name, t.q.n, m, LIMIT)]["usable"] for t in kept
                    ),
                    "both": sum(r["usable"] for r in later),
                    "lost_flow": sum(not r["flow"] for r in later),
                    "lost_topic": sum(not r["compatible"] for r in later),
                    "contradiction": sum(r["C_any"] for r in later),
                    "repetition": sum(r["repeat_any"] for r in later),
                    "abstain": sum(r["abstain"] for r in later),
                },
            )


class Pairing(NamedTuple):
    """Compare the exact same openings."""

    panel: str
    a: str
    b: str
    trials: list[Trial]

    def minimum(self, n: int) -> list[Trial]:
        """Hold both writers to the same lower bound on emitted length."""
        return [
            t
            for t in self.trials
            if min(len(t.forms[m].answer.words) for m in (self.a, self.b)) >= n
        ]

    def different(self, w: int) -> list[Trial]:
        """Select on visible answer and stop at the evaluation horizon."""
        return [
            t
            for t in self.trials
            if t.forms[self.a].answer.at(w) != t.forms[self.b].answer.at(w)
        ]

    def alternatives(self, w: int) -> list[Trial]:
        """Exclude a literal author match by either writer."""
        return [
            t
            for t in self.trials
            if all(
                t.forms[m].answer.at(w) != t.forms["author"].answer.at(w)
                for m in (self.a, self.b)
            )
        ]


def contrast(out: Tables, values: Counts, pair: Pairing, w: int, subset: str) -> None:
    """Count paired wins and losses. For harms, a win means more of the harm."""
    panel = pair.panel
    if not pair.trials:
        return
    fields = CORE + MORE if subset == "all" else CORE
    data = [
        (
            values[(panel, t.q.n, pair.a, w)],
            values[(panel, t.q.n, pair.b, w)],
        )
        for t in pair.trials
    ]
    for field in fields:
        out.add(
            "paired",
            {
                "panel": panel,
                "a": pair.a,
                "b": pair.b,
                "window": w,
                "subset": subset,
                "measure": field,
                "articles": len(pair.trials),
                "a_only": sum(a[field] > b[field] for a, b in data),
                "b_only": sum(a[field] < b[field] for a, b in data),
                "both": sum(a[field] and b[field] for a, b in data),
                "neither": sum(not a[field] and not b[field] for a, b in data),
            },
        )


def comparisons(out: Tables, p: Panel, values: Counts) -> None:
    """Compare natural methods, then test sensitivity to sample restrictions."""
    methods = [
        ("combined6", "literal6"),
        ("combined6", "history6"),
        ("literal6", "history6"),
    ]
    if p.name == "open":
        methods.extend(
            [
                ("combined1", "literal1"),
                ("combined1", "history1"),
                ("combined6", "combined1"),
                ("literal6", "literal1"),
                ("history6", "history1"),
                ("author", "foreign"),
            ]
        )
    for a, b in methods:
        pair = Pairing(
            p.name, a, b, [t for t in p.cases if a in t.forms and b in t.forms]
        )
        for w in WINDOWS:
            contrast(out, values, pair, w, "all")
            if (a, b) != methods[0]:
                continue
            cuts = {
                "different": pair.different(w),
                "neither_author": pair.alternatives(w),
                "untrimmed": [
                    t for t in pair.trials if OMITTED not in t.forms[a].given
                ],
                "clear": [t for t in pair.trials if t.clean],
            }
            if w == LIMIT:
                cuts["seven"] = pair.minimum(SHORT + 1)
                cuts["full"] = pair.minimum(LIMIT)
                for label, items in (
                    ("six", pair.trials),
                    ("seven", cuts["seven"]),
                    ("full", cuts["full"]),
                ):
                    cuts[f"usable_{label}"] = [
                        t
                        for t in items
                        if all(
                            values[(p.name, t.q.n, m, SHORT)]["usable"] for m in (a, b)
                        )
                    ]
            for label, items in cuts.items():
                contrast(out, values, Pairing(p.name, a, b, items), w, label)


def interactions(out: Tables, p: Panel, values: Counts) -> None:
    """Count article-level consequences of crossing the two occupied positions."""
    distant = [
        t
        for t in p.cases
        if t.forms["XX"].given[-SHORT:] == t.forms["YY"].given[-SHORT:]
    ]
    for w in WINDOWS:
        for subset, items in (
            ("all", p.cases),
            ("unique", [t for t in p.cases if t.unique]),
            ("distant", distant),
        ):
            for a, b in (("XX", "XY"), ("YY", "YX")):
                contrast(out, values, Pairing(p.name, a, b, items), w, subset)
            for field in CORE + MORE:
                arms = ("XX", "XY", "YX", "YY")
                # Materialize per article so both directions use the same observations.
                rows = [
                    tuple(values[(p.name, t.q.n, arm, w)][field] for arm in arms)
                    for t in items
                ]
                differences = [xx + yy - xy - yx for xx, xy, yx, yy in rows]
                out.add(
                    "interaction",
                    {
                        "window": w,
                        "subset": subset,
                        "measure": field,
                        "articles": len(items),
                        **{
                            arm: sum(row[i] for row in rows)
                            for i, arm in enumerate(arms)
                        },
                        "sum": sum(differences),
                        "positive": sum(d > 0 for d in differences),
                        "zero": differences.count(0),
                        "negative": sum(d < 0 for d in differences),
                    },
                )


def report(
    book: Book, ratings: Ratings, target: Path, flags: Path | None = None
) -> None:
    """Publish descriptive tables without selecting a winner or revising any grade."""
    out = Tables()
    reliability(out, ratings)
    values = collect(out, book, ratings)
    for panel in book.panels:
        totals(out, panel, values)
        if panel.name == "cross":
            interactions(out, panel, values)
        else:
            comparisons(out, panel, values)
    if flags is not None:
        origins(out, book, values, flags)
    out.save(target)
