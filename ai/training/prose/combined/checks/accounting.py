"""Cross-check identities across the published aggregates without raw prose or positions."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.prose.combined.checks.report import rows

if TYPE_CHECKING:
    from ai.training.prose.combined.checks.report import Row

type Entry = tuple[str, ...]
type Table = dict[Entry, Row]
PERFORMANCE = ("n", "changed", "before", "after", "gains", "losses")
METHODS = ("one", "strong", "history")


def table(folder: Path, name: str, *fields: str) -> Table:
    """Reject duplicated groups or unlabelled data."""
    data = {}
    for r in rows(folder / (name + ".tsv")):
        key = tuple(r[field] for field in fields)
        if key in data:
            raise ValueError((name, key))
        data[key] = r
    return data


def fields(r: Row, columns: Entry = PERFORMANCE) -> tuple[int, ...]:
    """Use exact integer comparisons and treat omitted groups as empty."""
    return tuple(int(r[k]) for k in columns) if r else (0,) * len(columns)


def require(condition: object, where: object) -> None:
    """Keep all consistency checks enabled even with optimized Python."""
    if not condition:
        raise ValueError(str(where))


def partition(total: Row, parts: list[Row], columns: Entry = PERFORMANCE) -> None:
    """Check a partition on every additive statistic, excluding article signs."""
    expected = fields(total, columns)
    if parts:
        actual = tuple(map(sum, zip(*(fields(p, columns) for p in parts), strict=True)))
    else:
        actual = (0,) * len(columns)
    require(expected == actual, (total, expected, actual))


def paired(r: Row) -> None:
    """Check elementary identities and the effects of deleting positive pages."""
    n, changed, before, after, gains, losses = fields(r)
    pages, positive, negative, net, best, ten = fields(
        r, ("pages", "up", "down", "net", "without_best", "without_ten")
    )
    require(
        0 <= before <= n and 0 <= after <= n and 0 <= gains + losses <= changed <= n, r
    )
    require(after - before == gains - losses == net and ten <= best <= net, r)
    require(
        positive + negative <= pages <= n and positive <= gains and negative <= losses,
        r,
    )


def scores(folder: Path) -> None:
    """Match outcome groups with exposure subsets and the conflicts table."""
    results = table(folder, "scores", "trial", "group", "comparison")
    visible = table(folder, "exposure", "trial", "scope", "group", "comparison")
    conflicts = table(folder, "conflicts", "trial", "winner", "challenger")
    for data in (results, visible, conflicts):
        for record in data.values():
            paired(record)
    for (trial, name, source), r in conflicts.items():
        if source == "any":
            selected = [
                v
                for (q, w, c), v in conflicts.items()
                if q == trial
                and c != "any"
                and (w in {"one", "strong"}) == (name == "protected")
            ]
            partition(r, selected)
    for ballot in ("next", "six"):
        for method in METHODS:

            def result(label: str, ballot: str = ballot, method: str = method) -> Row:
                return results[(ballot, label, method)]

            partition(result("through"), [result("six"), result("short")])
            partition(result("next"), [result("ordinary"), result("terminal")])
            reference = result("ordinary" if ballot == "next" else "six")
            groups = {
                (scope, key): r
                for (b, scope, key, m), r in visible.items()
                if b == ballot and m == method
            }
            verify_exposures(groups, reference, ballot)


def verify_exposures(
    groups: dict[tuple[str, str], Row], reference: Row, ballot: str
) -> None:
    """Check exact decompositions of real positions and novel targets."""
    fresh = groups[("new", "all")]
    for scope in (
        "winner",
        "eligible_count",
        "source",
        "positions_on_left",
        "training_positions_on_left",
    ):
        partition(reference, [r for (s, _), r in groups.items() if s == scope])
    for a, b in (("known", "unknown"), ("first_paragraph", "later_paragraph")):
        partition(reference, [groups.get(("text", x), {}) for x in (a, b)])
    partition(fresh, [groups.get(("new", x), {}) for x in ("known", "unknown")])
    partition(fresh, [r for (s, _), r in groups.items() if s == "new_source"])
    if ballot == "next":
        partition(reference, [r for (s, _), r in groups.items() if s == "pair"])
        partition(fresh, [groups[("pair", "absent")]])
        partition(
            fresh,
            [groups[("positions_on_left", "alone")], groups[("source", "absent")]],
        )
        partition(
            fresh, [r for (s, _), r in groups.items() if s == "unknown_in_new_pair"]
        )
    else:
        partition(fresh, [groups[("source", "absent")]])
        for scope in {
            s for s, _ in groups if s.startswith(("T_", "all_", "new_first_pair"))
        }:
            partition(fresh, [r for (s, _), r in groups.items() if s == scope])


def offers(folder: Path) -> None:
    """Reconcile novel answer counts, donor accounting and direction checks."""
    fresh = table(folder, "new", "trial", "group")
    coverage = table(folder, "coverage", "trial", "method")
    for (b, m), r in coverage.items():
        issue, prior, absent, hit = fields(r, ("issued_real", "seen", "new", "new_hit"))
        require(issue == prior + absent and hit <= absent, r)
        if m == "combined":
            require((absent, hit) == fields(fresh[(b, "all")], ("written", "exact")), r)
        else:
            require(absent == hit == 0, r)
    for (g, _, _), r in table(folder, "donors", "group", "unit", "selection").items():
        require(
            fields(fresh[("six", g)], ("written", "eligible", "exact"))
            == fields(r, ("proposals", "eligible", "hits")),
            r,
        )
    direction_checks(folder, fresh)


def direction_checks(folder: Path, fresh: Table) -> None:
    """Partition the immediate and earlier reversal counts."""
    direction = table(folder, "direction", "set", "evidence", "group", "back")
    for label in ("all", "first"):
        for offset in ("1", "2"):
            totals = direction[(label, "all", "all", offset)]
            alternatives = [
                direction.get((label, k, "all", offset), {})
                for k in ("ending", "article", "training", "absent")
            ]
            partition(
                totals,
                alternatives,
                (
                    "n",
                    "correct",
                    "active",
                    "trial",
                    "echo",
                    "changed",
                    "gains",
                    "losses",
                ),
            )
            size = "written" if label == "all" else "forms"
            require(totals["n"] == fresh[("next", "all")][size], totals)
    for r in direction.values():
        n, active, trial, control, changed, up, down = fields(
            r, ("n", "active", "trial", "echo", "changed", "gains", "losses")
        )
        require(trial - control == up - down and up + down <= changed <= active <= n, r)


def continuations(folder: Path) -> None:
    """Compare shifted donor scores with the independent reopening calculation."""
    further = table(folder, "further", "group", "method")
    for (g, size, m), r in table(folder, "chains", "group", "length", "method").items():
        require(
            int(r["after"]) - int(r["restart"]) == int(r["gains"]) - int(r["losses"]), r
        )
        if m == "fixed" and (g, "moved") in further:
            values = further[(g, "moved")]
            name = size.replace("12", "twelve").replace("7", "seven")
            d = "n" if size.startswith("through") else "has_" + name
            require(r["n"] == values[d] and r["after"] == values[name], r)


def bounds(folder: Path) -> None:
    """Every actual successful reply must clear every necessary screen."""
    lookup = table(folder, "bound", "scope", "condition")
    for group in ("all", "clear", "letters", "unknown"):
        part = {k: r for (s, k), r in lookup.items() if s == group}
        counts = [
            part[k]
            for k in (
                "fresh",
                "available",
                "two_or_three",
                "separate",
                "attached",
                "screen",
                "possible",
            )
        ]
        require(
            len({r["hits"] for r in counts})
            == len({r["hit_pages"] for r in counts})
            == 1,
            group,
        )
        sizes = [int(r["trials"]) for r in counts]
        require(sizes == sorted(sizes, reverse=True), sizes)
        for keys in (
            ("return_only", "slot_only", "both"),
            ("permits_equal", "must_shift"),
            ("with_B", "only_without_B"),
            ("no_B", "requires_B"),
        ):
            partition(
                part["possible"], [part[name] for name in keys], ("trials", "hits")
            )


def titles(folder: Path) -> None:
    """Missing labels, overlap and agreement on both sides are distinct events."""
    for r in rows(folder / "titles.tsv"):
        n, both, some, cross, rep = fields(
            r, ("n", "both", "any_title", "separate_articles", "both_replicated")
        )
        require(
            n == sum(fields(r, ("neither", "x_only", "y_only", "both")))
            and n >= both >= some >= cross >= rep,
            r,
        )
    for r in rows(folder / "titles_controls.tsv"):
        n, control, actual, gain, loss, hits = fields(
            r, ("n", "displaced", "actual", "gains", "losses", "actual_and_hit")
        )
        require(
            actual - control == gain - loss and gain + loss <= n and hits <= actual, r
        )


def verify(folder: Path) -> None:
    """Check all published files without reading the local experiment directory."""
    for test in (scores, offers, continuations, bounds, titles):
        test(folder)
    print(folder, "aggregate checks passed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", choices=("pilot", "dev", "test"))
    a = parser.parse_args()
    verify(Path(__file__).parent / "results" / a.name)
