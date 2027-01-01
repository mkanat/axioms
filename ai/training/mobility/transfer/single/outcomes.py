"""Tabulate designated uses, controls and paired reversals."""

from __future__ import annotations

import sys
from collections import Counter
from typing import TYPE_CHECKING

from .common import table
from .compare import pool
from .encode import HERE
from .power import design
from .review import ballots

if TYPE_CHECKING:
    from collections.abc import Iterable
type Row = dict[str, str]


def write(name: str, header: str, values: Iterable[list[str | int | float]]) -> None:
    """Check widths on export."""
    with (HERE / f"{name}.tsv").open("w", encoding="utf-8") as out:
        print(*header.split(), sep="\t", file=out)
        for r in values:
            if len(r) != len(header.split()):
                raise ValueError(r)
            print(*r, sep="\t", file=out)


def attach(stage: str, votes: dict[str, Row]) -> list[Row]:
    """Join without leaking any method into the review."""
    return [
        r
        | {
            "final": votes[r["id"]]["final"],
            "agreed": votes[r["id"]]["a"] + votes[r["id"]]["b"],
        }
        for r in table(HERE / f"{stage}.tsv")
    ]


def numbers(rows: list[Row]) -> list[int | float]:
    """One attempt per row. Uncertain cases never count as grammatical successes."""
    c = Counter(r["final"] for r in rows)
    return [
        len(rows),
        c["P"],
        c["F"],
        c["U"],
        sum(r["agreed"] == "FF" for r in rows),
        round(100 * c["P"] / len(rows), 3) if rows else 0,
    ]


def census() -> None:
    """Show destination dominance, control performance and source sensitivity."""
    votes = ballots("first")
    items = attach("first", votes)
    print("disputed", sum(v["a"] != v["b"] for v in votes.values()), "of", len(votes))
    print(
        "controls",
        Counter(
            votes[k]["final"] for k in (HERE / "controls.txt").read_text().splitlines()
        ),
    )
    result = []
    for m in sorted({r["check"] for r in items}):
        subset = [r for r in items if r["check"] == m]
        docs = {r["doc"] for r in subset}
        dest = Counter(r["b"] for r in subset)
        b, n = dest.most_common(1)[0]
        rest = [r for r in subset if r["b"] != b]
        left = [numbers([r for r in subset if r["doc"] != d])[-1] for d in docs]
        result.append(
            [
                m,
                *numbers(subset),
                len(docs),
                len(dest),
                b,
                n,
                *numbers(rest),
                min(left),
                max(left),
            ]
        )
    write(
        "first-results",
        "check n pass fail uncertain both_fail rate docs destinations mode uses rest rest_pass rest_fail rest_uncertain rest_both_fail rest_rate omit_low omit_high",
        result,
    )


def paired(left: list[Row], right: list[Row]) -> list[str | int | float]:
    """Separate correct choices gained from those lost."""
    pairs = Counter(
        (x["final"] == "P", y["final"] == "P") for x, y in zip(left, right, strict=True)
    )
    good = pairs[(False, True)]
    bad = pairs[(True, False)]
    return [
        len(left),
        pairs[(True, True)],
        bad,
        good,
        pairs[(False, False)],
        round(100 * (good - bad) / len(left), 2) if left else "-",
    ]


def comparisons() -> None:
    """Score the same 640 questions for each rule and reverse qualifying pairs."""
    votes = ballots("first", "pairs")
    items = attach("pairs", votes)
    total = len(pool())
    groups = {
        m: [r for r in items if r["check"] == m]
        for m in sorted({r["check"] for r in items})
    }
    f, r = groups.pop("forward"), groups.pop("reverse")
    out = []
    delta = []
    for m, group in groups.items():
        if [q["a"] for q in group] != [q["a"] for q in groups["control"]]:
            raise ValueError(m)
        for label, valid in [
            ("all", "012seen"),
            ("new", "012"),
            ("one", "1"),
            ("two", "2"),
            ("neither", "0"),
            ("seen", "seen"),
        ]:
            subset = [q for q in group if q["novelty"] in valid]
            dest = Counter(q["b"] for q in subset)
            critical, power = (
                design(total, len(subset), 9, 10)
                if label == "all" and m != "control"
                else (0, 0)
            )
            out.append(
                [
                    m,
                    label,
                    *numbers(subset),
                    len(dest),
                    *(dest.most_common(1)[0] if dest else ("-", 0)),
                    critical,
                    round(float(power), 5),
                ]
            )
        for base in sorted({"control", m.split("-")[0] + "-dir"} & groups.keys() - {m}):
            for new in (False, True):
                both = [
                    (a, b)
                    for a, b in zip(groups[base], group, strict=True)
                    if not new or "seen" not in {a["novelty"], b["novelty"]}
                ]
                delta.append(
                    [
                        base,
                        m,
                        "new" if new else "all",
                        *paired([x for x, _ in both], [y for _, y in both]),
                    ]
                )
    write(
        "pairs-results",
        "method cases n pass fail uncertain both_fail rate destinations mode uses threshold power",
        out,
    )
    write(
        "pairs-changes",
        "base replacement cases n both lost gained neither net_pp",
        delta,
    )
    reverse(f, r)


def reverse(f: list[Row], r: list[Row]) -> None:
    """Keep one question for each direction, then cap repeated destinations."""
    if [(a["b"], a["a"]) for a in f] != [(b["a"], b["b"]) for b in r]:
        raise ValueError("Unpaired")
    used = set()
    out = []
    for a, b in zip(f, r, strict=True):
        if a["b"] not in used:
            out.append((a, b))
        used.add(a["b"])
    top = Counter(a["b"] for a in f).most_common(1)[0][0]
    results = []
    for name, sub in [
        ("all", list(zip(f, r, strict=True))),
        ("once", out),
        ("omit", [(a, b) for a, b in zip(f, r, strict=True) if a["b"] != top]),
    ]:
        left = [a for a, _ in sub]
        right = [b for _, b in sub]
        results.append(
            [
                name,
                *paired(left, right),
                *numbers(left)[1:],
                *numbers(right)[1:],
                len({a["b"] for a in left}),
                len({(b["row"], b["index"]) for b in right}),
            ]
        )
    write(
        "reverse",
        "cases n both forward_only reverse_only neither reverse_gain_pp fp ff fu fb fr rp rf ru rb rr words slots",
        results,
    )


if __name__ == "__main__":
    if "pairs" in sys.argv:
        comparisons()
    else:
        census()
