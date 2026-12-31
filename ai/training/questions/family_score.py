"""Score whole answers and isolate the extra decision at the shared site."""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from typing import TYPE_CHECKING

from ai.training.questions.audit import Lookup, normalized, reachable
from ai.training.questions.families import Family, read
from ai.training.questions.family import EARLIER, FamilyStudy
from ai.training.questions.panel import HERE, fingerprint
from ai.training.questions.run import Observations
from ai.training.questions.score import directions, methods, metrics, scores

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.questions.panel import Words
    from ai.training.questions.score import Request


def source(q: Request) -> Words:
    """Fold an isolated input as in the original request."""
    return tuple(q.row["source"].casefold().split())


def main_role(q: Request, family: Family) -> list[str]:
    """Classify the original arrangement independently of the proposed answers."""
    seq = source(q)
    site = family.site(seq)
    if site is None:
        return ["other"]
    root, ending = family.parts[seq[site]]
    tell = seq[-1] == "?"
    if root != (family.roots.end if tell else family.roots.middle):
        return ["opposite", "member"]
    groups = ["main", "member", "direct" if ending in family.direct else "additional"]
    if site == int(tell):
        groups.append("first")
    return groups


def groups(rows: list[Request], family: Family) -> Iterator[tuple[str, list[Request]]]:
    """Separate family orientation, additional endings and origins of the requests."""
    parts: dict[str, list[Request]] = defaultdict(list)
    for q in rows:
        for key in main_role(q, family):
            parts[key].append(q)
    for key in ("member", "main", "direct", "additional", "first", "opposite", "other"):
        yield key, parts[key]
    for key in ("CK", "other-authors"):
        yield (
            key,
            [q for q in parts["main"] if (q.row["owner"] == "CK") == (key == "CK")],
        )


def disagree(q: Request) -> bool:
    """Check whether choosing between just these proposals explains a disagreement."""
    return (
        q.a != q.b
        and "-" not in {q.a, q.b}
        and (
            (q.matches("base", q.a) and q.matches("swap", q.b))
            or (q.matches("base", q.b) and q.matches("swap", q.a))
        )
    )


def report(cases: list[Request], family: Family) -> None:
    """Keep total, agreement and eligible change counts for each fixed rule."""
    records = []
    for direction, items in directions(cases):
        for label, rows in groups(items, family):
            base = {q.row["uid"] for q in rows if q.matches("base")}
            possible = sum(q.matches("base") or q.matches("swap") for q in rows)
            disputed = sum(disagree(q) for q in rows)
            print(
                direction, label, len(rows), "reachable", possible, "disputed", disputed
            )
            for method in methods(rows):
                change = [q for q in rows if q.row[method] != q.row["base"]]
                records.append(
                    {
                        "direction": direction,
                        "sample": label,
                        "method": method,
                        **metrics(rows, method, base),
                        "reachable": possible,
                        "split_choice": disputed,
                        "changed": len(change),
                        "changed_agreed": sum(q.accepted for q in change),
                    }
                )
    with (HERE / "family-scores.tsv").open("w", encoding="utf-8", newline="") as file:
        out = csv.DictWriter(
            file, list(records[0]), delimiter="\t", lineterminator="\n"
        )
        out.writeheader()
        out.writerows(records)


def novelty(cases: list[Request], family: Family) -> None:
    """Check disjoint groups and both forms against the complete train partition."""
    old = [q.row["component"] for label in EARLIER for q in scores(label)]
    all_ids = old + [q.row["component"] for q in cases]
    if len(set(all_ids)) != len(all_ids):
        raise ValueError("Repeated group")
    print("Distinct held-out groups", len(all_ids))
    lookup = Lookup()
    wanted = ("base", "swap", "origin")
    for q in cases:
        for key in ("source", *wanted):
            lookup.add(normalized(q.row[key]))
    lookup.scan()

    def clean(q: Request, method: str) -> bool:
        x = normalized(q.row[method])
        return x not in lookup.contained and x not in lookup.near

    for direction, items in directions(cases):
        print(
            direction,
            "source full matches",
            sum(normalized(q.row["source"]) in lookup.full for q in items),
        )
        for label, rows in groups(items, family):
            if label not in {"main", "opposite", "additional"}:
                continue
            clean_src = [q for q in rows if q.accepted and clean(q, "source")]
            for key in ("base", "oriented", "signed"):
                ok = [q for q in rows if q.matches(key)]
                print(
                    direction,
                    label,
                    key,
                    len(ok),
                    "uncopied",
                    sum(normalized(q.row[key]) not in lookup.contained for q in ok),
                    "clean inputs exact",
                    sum(q.matches(key) for q in clean_src),
                    "of",
                    len(clean_src),
                    "both clean",
                    sum(clean(q, key) and clean(q, "source") for q in ok),
                )


def replay() -> None:
    """Revisit the panel whose errors motivated this investigation."""
    qs = [q for q in scores("fresh") if q.row["direction"] == "tell" and q.accepted]
    study = FamilyStudy([source(q) for q in qs])
    results = [study.outputs(source(q)) for q in qs]
    possible = 0
    for q in qs:
        if reachable(q):
            possible += 1
            continue
        row = source(q)
        site = study.family.site(row)
        if site is not None:
            p, f = study.family.parts[row[site]]
            u, v, w = study.family.roots
            other = (w if p == v else v) + f
            if p != u and other in study.family.parts:
                altered = (*row[:site], other, *row[site + 1 :])
                possible += reachable(
                    q._replace(row={**q.row, "source": " ".join(altered)})
                )
    print("earlier reachable", sum(map(reachable, qs)), "now", possible, "of", len(qs))
    for method in results[0]:
        pairs = [
            (q.matches("peak"), fingerprint(r[method]) == q.a)
            for q, r in zip(qs, results, strict=True)
        ]
        print(
            method,
            "exact",
            sum(b for a, b in pairs),
            "gained",
            pairs.count((False, True)),
            "lost",
            pairs.count((True, False)),
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit", action="store_true")
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    if args.replay:
        replay()
    else:
        requests = scores("family")
        group = Family(read(), Observations("full").usage)
        report(requests, group)
        if args.audit:
            novelty(requests, group)
