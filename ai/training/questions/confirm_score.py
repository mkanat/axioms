"""Check the competing return rules on natural inputs and the second intervention."""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from typing import TYPE_CHECKING

from ai.training.questions.audit import Lookup, normalized
from ai.training.questions.confirm import cut, excluded
from ai.training.questions.family import EARLIER
from ai.training.questions.family_score import source
from ai.training.questions.panel import HERE
from ai.training.questions.run import Observations
from ai.training.questions.score import methods, metrics, scores

if TYPE_CHECKING:
    from ai.training.questions.score import Request

type Requests = list[Request]
type Groups = dict[tuple[str, str, str], Requests]


def markers() -> set[str]:
    """Read the expansion and two most frequent insertions from the discovery log."""
    with (HERE / "separate-counts.tsv").open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file, delimiter="\t"))
    x = next(r["word"] for r in rows if r["search"] == "expansion")
    more = sorted(
        (r for r in rows if r["search"] == "insertion"), key=lambda r: -int(r["total"])
    )
    return {x, more[0]["word"], more[1]["word"]}


def categories(cases: Requests, book: Observations) -> Groups:
    """Keep natural cases and altered cases distinct."""
    groups: Groups = defaultdict(list)
    mass = markers()
    for q in cases:
        s = source(q)
        mode = (
            "movement" if s[0] in book.mobile - book.ends - {book.add} else "addition"
        )
        if q.row["uid"].isdecimal():
            position = cut(s, book)
            if not position:
                raise ValueError("No observed opening")
            key = s[position]
            groups[("natural", mode, "all")].append(q)
            if key in mass:
                groups[("natural", mode, key)].append(q)
                groups[("natural", mode, "marked")].append(q)
            else:
                groups[("natural", mode, "other")].append(q)
        else:
            groups[("altered", mode, q.row["uid"][0])].append(q)
    return groups


def individual(groups: Groups) -> None:
    """Count complete answers and changes on previously unseen requests."""
    records = []
    for (kind, mode, label), items in sorted(groups.items()):
        base = {q.row["uid"] for q in items if q.matches("previous")}
        for method in methods(items):
            records.append(
                {
                    "sample": kind,
                    "movement": mode,
                    "part": label,
                    "method": method,
                    **metrics(items, method, base),
                    "changes": sum(q.row[method] != q.row["previous"] for q in items),
                }
            )
    with (HERE / "confirm-scores.tsv").open("w", encoding="utf-8", newline="") as file:
        out = csv.DictWriter(
            file, list(records[0]), delimiter="\t", lineterminator="\n"
        )
        out.writeheader()
        out.writerows(records)


def paired(cases: Requests, groups: Groups) -> None:
    """Require agreement on both questions before comparing exact success on both."""
    block = {q.row["uid"]: i // 480 for i, q in enumerate(cases)}
    with (HERE / "confirm-pairs.tsv").open("w", encoding="utf-8", newline="") as file:
        out = csv.writer(file, delimiter="\t", lineterminator="\n")
        out.writerow(
            (
                "movement",
                "method",
                "pairs",
                "agreed",
                "a",
                "b",
                "both",
                "gained",
                "lost",
            )
        )
        for mode in ("movement", "addition"):
            left = groups[("altered", mode, "a")]
            right = {q.row["component"]: q for q in groups[("altered", mode, "b")]}
            both = []
            for q in left:
                r = right.pop(q.row["component"])
                if (
                    block[q.row["uid"]] == block[r.row["uid"]]
                    or source(q)[:2] != source(r)[:2]
                    or sum(x != y for x, y in zip(source(q), source(r), strict=True))
                    != 1
                ):
                    raise ValueError("Invalid pair or batch")
                if q.accepted and r.accepted:
                    both.append((q, r))
            if right:
                raise ValueError("Unpaired row")
            base = {
                a.row["uid"]
                for a, b in both
                if a.matches("previous") and b.matches("previous")
            }
            for method in methods(cases):
                hits = {
                    a.row["uid"]
                    for a, b in both
                    if a.matches(method) and b.matches(method)
                }
                out.writerow(
                    (
                        mode,
                        method,
                        len(left),
                        len(both),
                        sum(a.matches(method) for a, b in both),
                        sum(b.matches(method) for a, b in both),
                        len(hits),
                        len(hits - base),
                        len(base - hits),
                    )
                )


def audit(cases: Requests, groups: Groups, book: Observations) -> None:
    """Verify prompt independence and inspect natural cases for near repetitions."""
    prior = (*EARLIER, "dev", "family", "repeat", "separate")
    old = excluded(prior)
    pairs = excluded(("separate",))
    earlier = {
        normalized(q.row["source"])
        for split in (*prior, "transfer")
        for q in scores(split)
    }
    natural = set()
    lookup = Lookup()
    for q in cases:
        uid = q.row["uid"]
        group = q.row["component"]
        if uid.isdecimal():
            if group in natural or group in old:
                raise ValueError("Repeated natural group")
            natural.add(group)
        elif group in pairs:
            raise ValueError("Earlier intervention repeated")
        x = normalized(q.row["source"])
        if x in earlier:
            raise ValueError("Repeated prompt")
        earlier.add(x)
        lookup.add(x)
        lookup.add(normalized(q.row["selected"]))
    print(len(natural), "distinct new groups")
    print(
        "Longer openings absorb an insertion",
        sum(
            "really" in source(q)[1 : cut(source(q), book)]
            for q in cases
            if q.row["uid"].isdecimal()
        ),
    )
    lookup.scan()
    for (kind, mode, label), items in sorted(groups.items()):
        if kind == "natural" and label in {"marked", "other"}:
            clean = [
                q
                for q in items
                if q.accepted
                and normalized(q.row["source"]) not in lookup.near
                and normalized(q.row["source"]) not in lookup.contained
            ]
            print(
                mode,
                label,
                len(items),
                len(clean),
                "clean agreed",
                {k: sum(q.matches(k) for q in clean) for k in methods(items)},
                "uncopied",
                sum(
                    q.matches("selected")
                    and normalized(q.row["selected"]) not in lookup.contained
                    for q in items
                ),
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit", action="store_true")
    args = parser.parse_args()
    requests = scores("confirm")
    table = Observations("full")
    sections = categories(requests, table)
    individual(sections)
    paired(requests, sections)
    if args.audit:
        audit(requests, sections, table)
