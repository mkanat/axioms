"""Evaluate effects of earlier positions on fresh, paired and book requests."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.questions.audit import Lookup, normalized
from ai.training.questions.conditions import Restrictions, contexts, count
from ai.training.questions.families import Family, read
from ai.training.questions.family import EARLIER
from ai.training.questions.family_score import source
from ai.training.questions.panel import HERE
from ai.training.questions.replicate import label
from ai.training.questions.run import Observations
from ai.training.questions.score import methods, metrics, scores

if TYPE_CHECKING:
    from ai.training.questions.score import Request

type Group = tuple[str, str, str]


def dataset(q: Request) -> str:
    """Distinguish books and interventions from the development groups."""
    uid = q.row["uid"]
    if uid.startswith("pg-"):
        return "books"
    if uid.startswith("pair-"):
        return "altered"
    return "dev"


def groups(cases: list[Request], family: Family) -> dict[Group, list[Request]]:
    """Classify requests by source and beginning in their original position."""
    grouped: dict[Group, list[Request]] = defaultdict(list)
    for q in cases:
        where = dataset(q)
        role = label(source(q), family)
        direction = q.row["direction"]
        grouped[(where, direction, role)].append(q)
        if where == "dev" and role == family.roots.end and direction == "tell":
            key = "CK" if q.row["owner"] == "CK" else "other-authors"
            grouped[(where, direction, key)].append(q)
    return grouped


def report(grouped: dict[Group, list[Request]]) -> None:
    """Use the earlier oriented proposal as the paired comparator."""
    records = []
    for (group, direction, member), items in sorted(grouped.items()):
        oriented = {q.row["uid"] for q in items if q.matches("oriented")}
        possible = sum(q.matches("base") or q.matches("swap") for q in items)
        print(group, direction, member, len(items), "ceiling", possible)
        for rule in methods(items):
            records.append(
                {
                    "sample": group,
                    "direction": direction,
                    "root": member,
                    "method": rule,
                    **metrics(items, rule, oriented),
                    "possible": possible,
                    "keep_exact": sum(
                        q.matches(rule) and q.matches("base") for q in items
                    ),
                    "change_exact": sum(
                        q.matches(rule)
                        and q.matches("swap")
                        and q.row["base"] != q.row["swap"]
                        for q in items
                    ),
                    "groups": len({q.row["component"] for q in items}),
                }
            )
    with (HERE / "repeat-scores.tsv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(
            file, list(records[0]), delimiter="\t", lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(records)


def pairs(cases: list[Request]) -> None:
    """Require success on both original and extended words with all else held fixed."""
    old = {q.row["uid"]: q for q in cases if dataset(q) == "dev"}
    all_pairs = []
    contrasts = Counter[str]()
    for q in cases:
        if dataset(q) == "altered":
            r = old[q.row["uid"].removeprefix("pair-")]
            if (
                r.row["component"] != q.row["component"]
                or source(r)[1:] != source(q)[1:]
                or not source(q)[0].startswith(source(r)[0])
            ):
                raise ValueError("Mismatched paired intervention")
            all_pairs.append((r, q))
            contrasts[source(r)[0]] += 1
    print("extensions", contrasts.most_common())
    agreed = [(a, b) for a, b in all_pairs if a.accepted and b.accepted]
    possible = [
        (a, b)
        for a, b in agreed
        if all(q.matches("base") or q.matches("swap") for q in (a, b))
    ]
    print(
        "both agreed",
        len(agreed),
        "possible",
        len(possible),
        "change then keep",
        sum(a.matches("swap") and b.matches("base") for a, b in agreed),
    )
    with (HERE / "repeat-pairs.tsv").open("w", encoding="utf-8", newline="") as file:
        out = csv.writer(file, delimiter="\t", lineterminator="\n")
        out.writerow(
            (
                "method",
                "pairs",
                "both_agreed",
                "possible",
                "original",
                "altered",
                "both",
                "choose_change_then_keep",
            )
        )
        for method in methods(cases):
            out.writerow(
                (
                    method,
                    len(all_pairs),
                    len(agreed),
                    len(possible),
                    sum(a.matches(method) for a, b in agreed),
                    sum(b.matches(method) for a, b in agreed),
                    sum(a.matches(method) and b.matches(method) for a, b in agreed),
                    sum(
                        a.row[method] == a.row["swap"]
                        and b.row[method] == b.row["base"]
                        for a, b in all_pairs
                    ),
                )
            )


def audit(
    cases: list[Request], batches: dict[Group, list[Request]], family: Family
) -> None:
    """Account for other panels and near repetitions without editing the sample."""
    earlier = {
        q.row["component"] for name in (*EARLIER, "family", "dev") for q in scores(name)
    }
    others = {normalized(q.row["source"]) for q in scores("transfer")}
    recent = [q.row["component"] for q in cases if dataset(q) == "dev"]
    if earlier.intersection(recent) or len(set(recent)) != len(recent):
        raise ValueError("The new groups are not distinct")
    print("Earlier groups", len(earlier), "new", len(recent))
    print(
        "Transfer input matches",
        sum(normalized(q.row["source"]) in others for q in cases),
    )
    lookup = Lookup()
    for q in cases:
        for method in ("source", "base", "swap"):
            lookup.add(normalized(q.row[method]))
    lookup.scan()
    for (kind, task, member), items in sorted(batches.items()):
        if task != "tell" or member != family.roots.end:
            continue
        clean = [
            q
            for q in items
            if q.accepted
            and normalized(q.row["source"]) not in lookup.near
            and normalized(q.row["source"]) not in lookup.contained
        ]
        print(
            kind,
            "sources in train",
            sum(normalized(q.row["source"]) in lookup.full for q in items),
            "clean agreed",
            len(clean),
            {
                k: sum(q.matches(k) for q in clean)
                for k in ("oriented", "first", "realigned")
            },
            "uncopied exact",
            sum(
                q.matches("realigned")
                and normalized(q.row["realigned"]) not in lookup.contained
                for q in items
            ),
        )
        if kind == "books":
            books = Counter(q.row["component"] for q in items if q.accepted)
            print("agreed books", len(books), books.most_common(5))


def details(family: Family) -> None:
    """Write the dependence counts and show which earlier Masses lost support."""
    tests = Restrictions(family)
    with (HERE / "conditions.tsv").open("w", encoding="utf-8", newline="") as file:
        out = csv.writer(file, delimiter="\t", lineterminator="\n")
        out.writerow(
            (
                "pass",
                "mark",
                "prefix",
                "anchors",
                "present",
                "of",
                "other_present",
                "other_of",
                "required",
            )
        )
        for name, values in tests.table.items():
            if name == "early":
                continue
            for (mark, p), c in values.items():
                out.writerow(
                    (
                        name,
                        mark,
                        p,
                        len(c.anchors),
                        c.yes_present,
                        c.yes,
                        c.no_present,
                        c.no,
                        int(c.required),
                    )
                )
    target = family.roots.end
    span, _ = contexts(family, ".", "full")
    before = count(span, set())
    first = tests.table["first"][(".", target)].anchors
    latter = tests.table["realigned"][(".", target)].anchors
    after = count(span, first)
    print(
        "main anchors kept",
        len(first & latter),
        "gained",
        len(latter - first),
        "lost",
        len(first - latter),
    )
    with (HERE / "anchors.tsv").open("w", encoding="utf-8", newline="") as file:
        out = csv.writer(file, delimiter="\t", lineterminator="\n")
        out.writerow(
            (
                "mass",
                "target",
                "others",
                "first",
                "target_after",
                "others_after",
                "second",
            )
        )
        for h in sorted(first | latter, key=lambda h: (-before[h][target], h)):
            a = before[h]
            b = after[h]
            out.writerow(
                (
                    h,
                    a[target],
                    a.total() - a[target],
                    int(h in first),
                    b[target],
                    b.total() - b[target],
                    int(h in latter),
                )
            )
    prior = [
        q
        for q in scores("family")
        if q.row["direction"] == "tell" and label(source(q), family) == target
    ]
    for q in prior:
        revised = tests.choices(
            source(q), tuple(q.row["base"].split()), tuple(q.row["swap"].split())
        )
        q.row.update({name: " ".join(seq) for name, seq in revised.items()})
    print(
        "exploratory",
        len(prior),
        sum(q.accepted for q in prior),
        {k: sum(q.matches(k) for q in prior) for k in tests.table},
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit", action="store_true")
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    root = Family(read(), Observations("full").usage)
    if args.details:
        details(root)
    else:
        requests = scores("repeat")
        sections = groups(requests, root)
        report(sections)
        pairs(requests)
        if args.audit:
            audit(requests, sections, root)
