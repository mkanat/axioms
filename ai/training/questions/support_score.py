"""Compare competing alignments on all selected groups and on new vocabulary."""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from fractions import Fraction
from typing import TYPE_CHECKING

from ai.training.questions.audit import Lookup, normalized
from ai.training.questions.confirm import excluded
from ai.training.questions.family_score import source
from ai.training.questions.insert_score import inventory, previous_groups, shorter
from ai.training.questions.insertions import site
from ai.training.questions.panel import HERE
from ai.training.questions.run import Observations
from ai.training.questions.score import methods, metrics, scores
from ai.training.questions.support import Evidence, rules

if TYPE_CHECKING:
    from ai.training.questions.score import Request

type Sample = list[Request]
type Sections = dict[tuple[str, str], Sample]


def read() -> dict[str, Evidence]:
    """Recover the prior counts with no use of the response digests."""
    with (HERE / "evidence.tsv").open(encoding="utf-8", newline="") as f:
        data = csv.reader(f, delimiter="\t")
        if next(data) != ["word", *Evidence._fields]:
            raise ValueError("Unrecognized evidence columns")
        return {t: Evidence(*map(int, rest)) for t, *rest in data}


def groups(
    items: Sample, book: Observations, table: dict[str, Evidence]
) -> tuple[Sections, Sections]:
    """Identify the same first opening in every arm and preserve direction."""
    parts: Sections = defaultdict(list)
    terms: Sections = defaultdict(list)
    marks = set(table)
    for q in items:
        d = q.row["direction"]
        s = source(q)
        p = site(s, book, marks)
        parts[(d, "sample")].append(q)
        parts[(d, "CK" if q.row["owner"] == "CK" else "other-authors")].append(q)
        if not p:
            parts[(d, "other")].append(q)
            continue
        z = s[p]
        terms[(d, z)].append(q)
        evidence = table[z]
        parts[(d, evidence.part())].append(q)
        if evidence.part() != "broad":
            parts[(d, "new")].append(q)
        if evidence.supported and not evidence.preferred:
            parts[(d, "conflict")].append(q)
        if evidence.preferred and not evidence.supported:
            parts[(d, "unsupported")].append(q)
        if evidence.preferred and evidence.supported and evidence.part() != "broad":
            parts[(d, "admitted")].append(q)
    return parts, terms


def report(parts: Sections, terms: Sections) -> None:
    """Include every method and each word's contribution without pooling the effects."""
    with (HERE / "support-words.tsv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        columns = list(methods(next(iter(parts.values()))))
        writer.writerow(("task", "word", "requests", "agreed", *columns))
        for (d, t), cases in sorted(terms.items()):
            writer.writerow(
                (
                    d,
                    t,
                    len(cases),
                    sum(q.accepted for q in cases),
                    *(sum(q.matches(method) for q in cases) for method in columns),
                )
            )
    records = []
    for (task, label), cases in sorted(parts.items()):
        baseline = {q.row["uid"] for q in cases if q.matches("broad")}
        combined = {q.row["uid"] for q in cases if q.matches("combined")}
        for method in columns:
            hits = {q.row["uid"] for q in cases if q.matches(method)}
            records.append(
                {
                    "task": task,
                    "part": label,
                    "method": method,
                    **metrics(cases, method, baseline),
                    "changed": sum(q.row["broad"] != q.row[method] for q in cases),
                    "combined_only": len(combined - hits),
                    "method_only": len(hits - combined),
                }
            )
    with (HERE / "support-scores.tsv").open("w", encoding="utf-8", newline="") as f:
        out = csv.DictWriter(f, list(records[0]), delimiter="\t", lineterminator="\n")
        out.writeheader()
        out.writerows(records)


def check_counts(evidence: dict[str, Evidence]) -> dict[str, set[str]]:
    """Test whether different thresholds and the simpler union can be distinguished."""
    broad, repeated, _ = inventory()
    variants = rules(broad, repeated, evidence)
    ratios = {
        Fraction(e.questions, e.changed + e.moved)
        for e in evidence.values()
        if e.changed + e.moved
    }
    print(
        "Closest ratios",
        max(r for r in ratios if r <= 1),
        min(r for r in ratios if r > 1),
        "combined equals exclusive or repeated",
        variants["combined"] == variants["exclusive"] | repeated,
    )
    return variants


def audit(
    cases: Sample, parts: Sections, book: Observations, evidence: dict[str, Evidence]
) -> None:
    """Check exact repetitions and near duplicates on both long and exposed inputs."""
    existing = previous_groups() | excluded(("insert",))
    ids = {q.row["component"] for q in cases}
    if len(ids) != len(cases) or ids & existing:
        raise ValueError("Repeated group")
    variants = check_counts(evidence)
    lookup = Lookup()
    clean = set()
    exposed = {}
    for q in cases:
        key = normalized(q.row["source"])
        if key in clean:
            raise ValueError("Repeated prompt")
        clean.add(key)
        lookup.add(key)
        forms = {k: shorter(q, book, v) for k, v in variants.items()}
        for s in set(forms.values()):
            lookup.add(s)
        exposed[q.row["uid"]] = forms
        lookup.add(normalized(q.row["combined"]))
    lookup.scan()
    print("Whole prompts seen", len(clean & lookup.full), "of", len(clean))
    for k in ("broad", "combined"):
        print(
            k,
            "shortened rows seen",
            sum(values[k] in lookup.full for values in exposed.values()),
            "removed at least one",
            sum(normalized(q.row["source"]) != exposed[q.row["uid"]][k] for q in cases),
        )
    clean_inputs = lookup.whole - lookup.near - lookup.contained
    for (d, label), items in sorted(parts.items()):
        if label not in {"sample", "admitted", "new", "conflict"}:
            continue
        strict = [
            q
            for q in items
            if q.accepted
            and normalized(q.row["source"]) in clean_inputs
            and set(exposed[q.row["uid"]].values()) <= clean_inputs
        ]
        print(
            d,
            label,
            "clean inputs and shortened",
            len(strict),
            {
                m: sum(q.matches(m) for q in strict)
                for m in ("repeated", "broad", "supported", "preferred", "combined")
            },
            "exact output absent as a training stretch",
            sum(
                q.matches("combined")
                and normalized(q.row["combined"]) not in lookup.contained
                for q in items
            ),
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit", action="store_true")
    args = parser.parse_args()
    requests = scores("support")
    observations = Observations("full")
    data = read()
    sections, entries = groups(requests, observations, data)
    report(sections, entries)
    if args.audit:
        audit(requests, sections, observations, data)
