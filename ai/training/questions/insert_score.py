"""Check temporary removal and restoration of one or more inserted words."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.corpus.tatoeba import DEST
from ai.training.questions.audit import Lookup, normalized
from ai.training.questions.confirm import excluded
from ai.training.questions.family import EARLIER
from ai.training.questions.family_score import source
from ai.training.questions.insertions import remove, site
from ai.training.questions.panel import HERE
from ai.training.questions.run import Observations, Transfer
from ai.training.questions.score import methods, metrics, scores

if TYPE_CHECKING:
    from ai.training.questions.panel import Words
    from ai.training.questions.score import Request

type Sample = list[Request]
type Sections = dict[tuple[str, str, str], Sample]


def inventory() -> tuple[set[str], set[str], set[str]]:
    """Read the observed inventory using the same support thresholds."""
    with (HERE / "inserted.tsv").open(encoding="utf-8", newline="") as f:
        observations = list(csv.DictReader(f, delimiter="\t"))
    broad = {r["word"] for r in observations}
    repeated = {r["word"] for r in observations if r["active"] == "1"}
    leaders = {
        r["word"] for r in sorted(observations, key=lambda r: -int(r["total"]))[:2]
    }
    return broad, repeated, leaders


def group(cases: Sample, book: Observations) -> Sections:
    """Identify support for the operation in the input, before inspecting answers."""
    broad, repeated, leaders = inventory()
    old = Transfer(book)
    collisions = {(h, x) for h, x in old.inverse if x in repeated}
    print(
        "Direct inverse entries at learned insertions",
        [(old.inverse[k], book.changes[old.inverse[k]]) for k in sorted(collisions)],
    )
    selected: Sections = defaultdict(list)
    counts = Counter[tuple[str, str]]()
    for q in cases:
        d = q.row["direction"]
        s = source(q)
        uid = q.row["uid"]
        if not uid.isdecimal():
            selected[("pair", s[0], uid[0])].append(q)
            continue
        selected[("natural", d, "all")].append(q)
        if not site(s, book, broad):
            selected[("natural", d, "other")].append(q)
            continue
        selected[("natural", d, "broad")].append(q)
        i = site(s, book, repeated)
        if not i:
            selected[("natural", d, "broad-only")].append(q)
            continue
        selected[("natural", d, "repeated")].append(q)
        selected[("natural", d, "leaders" if s[i] in leaders else "others")].append(q)
        depth = remove(s, i, repeated, once=False) - i
        counts[(d, f"depth-{depth}")] += 1
        if depth >= 2:
            selected[("natural", d, "several")].append(q)
        if d == "tell":
            selected[
                ("natural", d, "spelling" if s[0] in book.ends else "addition")
            ].append(q)
            if (s[0], s[i]) in collisions:
                selected[("natural", d, "collision")].append(q)
                counts[(s[0], s[i])] += 1
        selected[
            ("natural", d, "CK" if q.row["owner"] == "CK" else "other-authors")
        ].append(q)
    print("Depth and collisions", counts)
    return selected


def summarize(groups: Sections) -> None:
    """Measure changes against the earlier complete writer in every group."""
    records = []
    for (sample, task, label), items in sorted(groups.items()):
        previous = {q.row["uid"] for q in items if q.matches("earlier")}
        for method in methods(items):
            records.append(
                {
                    "sample": sample,
                    "task": task,
                    "part": label,
                    "method": method,
                    **metrics(items, method, previous),
                    "changed": sum(q.row["earlier"] != q.row[method] for q in items),
                }
            )
    with (HERE / "insert-scores.tsv").open("w", encoding="utf-8", newline="") as f:
        out = csv.DictWriter(f, list(records[0]), delimiter="\t", lineterminator="\n")
        out.writeheader()
        out.writerows(records)


def paired(cases: Sample, groups: Sections, book: Observations) -> None:
    """Check for success at both depths on the same source."""
    blocks = {q.row["uid"]: i // 640 for i, q in enumerate(cases)}
    with (HERE / "insert-pairs.tsv").open("w", encoding="utf-8", newline="") as file:
        out = csv.writer(file, delimiter="\t", lineterminator="\n")
        out.writerow(
            (
                "initial",
                "method",
                "pairs",
                "both_agreed",
                "one",
                "two",
                "both",
                "gained",
                "lost",
            )
        )
        for h in sorted(book.ends):
            first = groups[("pair", h, "a")]
            remaining = {q.row["component"]: q for q in groups[("pair", h, "b")]}
            agreed = []
            for q in first:
                r = remaining.pop(q.row["component"])
                s, t = source(q), source(r)
                if (
                    blocks[q.row["uid"]] == blocks[r.row["uid"]]
                    or len(s) + 1 != len(t)
                    or not any(s == t[:i] + t[i + 1 :] for i in range(3, len(t) - 1))
                ):
                    raise ValueError("Wrong intervention or placement")
                if q.accepted and r.accepted:
                    agreed.append((q, r))
            if remaining or len(first) != 80:
                raise ValueError("Wrong number of pairs")
            base = {
                q.row["uid"]
                for q, r in agreed
                if q.matches("once") and r.matches("once")
            }
            for method in methods(first):
                hits = {
                    q.row["uid"]
                    for q, r in agreed
                    if q.matches(method) and r.matches(method)
                }
                out.writerow(
                    (
                        h,
                        method,
                        len(first),
                        len(agreed),
                        sum(q.matches(method) for q, r in agreed),
                        sum(r.matches(method) for q, r in agreed),
                        len(hits),
                        len(hits - base),
                        len(base - hits),
                    )
                )


def shorter(q: Request, book: Observations, repeated: set[str]) -> Words:
    """Compute the exact input exposed by setting aside all active insertions."""
    seq = source(q)
    i = site(seq, book, repeated)
    if i:
        j = remove(seq, i, repeated, once=False)
        seq = (*seq[:i], *seq[j:])
    return normalized(" ".join(seq))


def check_pairs(groups: Sections, book: Observations, clean: set[str]) -> None:
    """Check composition and longer openings on the same underlying questions."""
    for h in sorted(book.ends):
        first = groups[("pair", h, "a")]
        second = {q.row["component"]: q for q in groups[("pair", h, "b")]}
        counts = Counter[str]()
        for q in first:
            r = second[q.row["component"]]
            s = source(q)
            t = source(r)
            p = next(i for i in range(3, len(t) - 1) if s == t[:i] + t[i + 1 :])
            counts["long opening"] += (*t[1 : p - 1], t[p]) in book.openings
            counts["changed"] += r.row["once"] != r.row["repeated"]
            if not (q.accepted and r.accepted):
                continue
            counts["changed and agreed"] += r.row["once"] != r.row["repeated"]
            if {q.row["uid"], r.row["uid"]} <= clean:
                counts["clean"] += 1
                for method in ("once", "repeated"):
                    counts[method] += q.matches(method) and r.matches(method)
        print("Pair", h, counts)


def previous_groups() -> set[str]:
    """Recover component labels including those from the unspaced study."""
    used = excluded((*EARLIER, "family", "dev", "repeat", "confirm", "separate"))
    ids = {
        ln.split("\t")[0]
        for ln in (HERE.parent / "movement_letters" / "separate.tsv")
        .read_text(encoding="utf-8")
        .splitlines()
    }
    with (
        (DEST / "test.groups").open(encoding="ascii") as gr,
        (DEST / "test.ids").open(encoding="ascii") as numbers,
    ):
        for group_id, uid in zip(gr, numbers, strict=True):
            if uid.strip() in ids:
                ids.remove(uid.strip())
                used.add(group_id.strip())
    if ids:
        raise ValueError("Unrecognized separate prompt")
    return used


def word_checks(groups: Sections, book: Observations) -> None:
    """Identify potential spelling clashes and losses among broader insertions."""
    broad, repeated, _ = inventory()
    collisions = groups[("natural", "tell", "collision")]
    print(
        "Collisions by initial word, longer opening and changed prediction",
        Counter(
            (
                s[0],
                not site(s, book, repeated, longest=True),
                q.row["earlier"] != q.row["repeated"],
            )
            for q in collisions
            for s in [source(q)]
        ),
    )
    for task in ("ask", "tell"):
        words = Counter[tuple[str, bool, bool]]()
        for q in groups[("natural", task, "broad-only")]:
            if q.accepted:
                s = source(q)
                z = s[site(s, book, broad)]
                words[(z, q.matches("earlier"), q.matches("broad"))] += 1
        print(task, "Broad-only by word, earlier exact, broad exact", words)


def audit(cases: Sample, groups: Sections, book: Observations) -> None:
    """Check group exclusion, containment, one-word edits and changes by contributor."""
    used = previous_groups()
    seen = set()
    lookup = Lookup()
    unique = set()
    _, repeated, _ = inventory()
    exposed = {q.row["uid"]: shorter(q, book, repeated) for q in cases}
    for q in cases:
        group_id = q.row["component"]
        if group_id in used:
            raise ValueError("Group in earlier study")
        if not q.row["uid"].startswith("b-"):
            if group_id in seen:
                raise ValueError("Repeated group")
            seen.add(group_id)
        key = normalized(q.row["source"])
        if key in unique:
            raise ValueError("Repeated source")
        unique.add(key)
        lookup.add(key)
        lookup.add(exposed[q.row["uid"]])
        lookup.add(normalized(q.row["repeated"]))
    print("Distinct groups", len(seen))
    lookup.scan()
    print("Exact whole inputs seen", len(unique & lookup.full))
    clean_both = {
        q.row["uid"]
        for q in cases
        if q.accepted
        and all(
            s not in lookup.near and s not in lookup.contained
            for s in (normalized(q.row["source"]), exposed[q.row["uid"]])
        )
    }
    check_pairs(groups, book, clean_both)
    word_checks(groups, book)
    for key, items in sorted(groups.items()):
        if key[0] == "natural" and key[2] not in {
            "repeated",
            "collision",
            "broad",
            "other",
        }:
            continue
        clean = [
            q
            for q in items
            if q.accepted
            and normalized(q.row["source"]) not in lookup.near
            and normalized(q.row["source"]) not in lookup.contained
        ]
        strict = [q for q in items if q.row["uid"] in clean_both]
        print(
            key,
            len(clean),
            "clean",
            {
                m: sum(q.matches(m) for q in clean)
                for m in ("earlier", "once", "repeated")
            },
            "uncopied",
            sum(
                q.matches("repeated")
                and normalized(q.row["repeated"]) not in lookup.contained
                for q in items
            ),
            "shorter exact training row",
            sum(q.accepted and exposed[q.row["uid"]] in lookup.full for q in items),
            "clean and shorter clean",
            len(strict),
            {
                m: sum(q.matches(m) for q in strict)
                for m in ("earlier", "once", "repeated")
            },
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit", action="store_true")
    args = parser.parse_args()
    data = scores("insert")
    table = Observations("full")
    parts = group(data, table)
    summarize(parts)
    paired(data, parts, table)
    if args.audit:
        audit(data, parts, table)
