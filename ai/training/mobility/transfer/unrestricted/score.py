"""Count every draw and compare controls, single changes and prior selections."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from itertools import starmap
from statistics import median

from ai.training.mobility.transfer.compose.books.run import decisions, selected
from ai.training.mobility.transfer.single.common import table
from ai.training.mobility.transfer.single.outcomes import numbers, paired

from .generate import HERE
from .intervals import design, interval
from .packets import allocate, questions, unresolved

type Item = dict[str, str]
type Samples = dict[str, list[Item]]
type Results = list[list[str | int | float]]
COLUMNS = "panel n pass fail unclear both_fail rate both_pass docs sources displays omit_low omit_high"


def save(name: str, columns: str, rows: Results) -> None:
    """Write compact data that can be checked without access to the corpus."""
    with (HERE / f"{name}.tsv").open("w", encoding="utf-8") as f:
        print(*columns.split(), file=f, sep="\t")
        for row in rows:
            if len(row) != len(columns.split()):
                raise ValueError(row)
            print(*row, file=f, sep="\t")


def checked(*, marked: bool = False) -> dict[str, Item]:
    """Check referral decisions, duplicate displays and packet alignment."""
    keys, packs = questions(marked=marked)
    prefix = "marked-" if marked else ""
    labels = table(HERE / (prefix + "votes.tsv"))
    votes = {v["id"]: v for v in labels}
    if len(votes) != len(labels) or votes.keys() != keys.keys():
        raise ValueError("Mismatched vote IDs")
    first = {k: (v["item"], v["a"], v["b"]) for k, v in votes.items()}
    required = {k for pack in unresolved(first, keys) for k in pack}
    log = table(HERE / (prefix + "reviews.tsv"))
    reviews = {r["id"]: r for r in log}
    if len(log) != len(reviews) or required != {
        k for k, v in reviews.items() if v["used"] == "1"
    }:
        raise ValueError("Referral mismatch")
    pending = allocate(8, {k: keys[k] for k in reviews}, "review")
    referrals = {
        k: f"{j:02}.{i:04}"
        for j, pack in enumerate(pending)
        for i, k in enumerate(pack)
    }
    for k, v in reviews.items():
        if referrals[k] != v["item"] or v["verdict"] not in {"P", "F", "U"}:
            raise ValueError(k)
        if k in required and v["verdict"] != votes[k]["final"]:
            raise ValueError(k)
    for j, pack in enumerate(packs):
        for i, k in enumerate(pack):
            v = votes[k]
            if v["item"] != f"{j:02}.{i:04}" or v["review"] != (
                referrals[k] if k in required else ""
            ):
                raise ValueError(k)
            if not {v["a"], v["b"], v["final"]} <= {"P", "F", "U"}:
                raise ValueError(k)
            if k not in required and v["final"] != v["a"]:
                raise ValueError(k)
    print(
        "Displays, different votes, reviews",
        len(keys),
        sum(v["a"] != v["b"] for v in labels),
        len(required),
    )
    return votes


def samples() -> Samples:
    """Reuse the label on repeated draws, with all controls kept separate."""
    votes = checked()
    data = defaultdict[(str, list[Item])](list)
    for r in table(HERE / "draws.tsv"):
        v = votes[r["id"]]
        group = data[r["panel"]]
        if int(r["draw"]) != len(group) or (r["source"] == r["id"]) != r[
            "panel"
        ].endswith("control"):
            raise ValueError(r)
        group.append(r | {"final": v["final"], "agreed": v["a"] + v["b"]})
    return data


def rates(label: str, rows: list[Item]) -> list[str | int | float]:
    """Describe the book mix, agreement and sensitivity to dropping one book."""
    docs = Counter(r["doc"] for r in rows)
    passed = Counter(r["doc"] for r in rows if r["final"] == "P")
    n, ok, *_ = numbers(rows)
    leave = [
        round(100 * (ok - passed[d]) / (n - count), 3)
        for d, count in docs.items()
        if count < n
    ]
    return [
        label,
        *numbers(rows),
        sum(r["agreed"] == "PP" for r in rows),
        len(docs),
        len({r["source"] for r in rows}),
        len({r["id"] for r in rows}),
        min(leave, default="-"),
        max(leave, default="-"),
    ]


def estimates(data: Samples) -> None:
    """Report planned intervals for passes, not-found outputs and first-try yield."""
    counts = {r["group"]: r for r in table(HERE / "coverage.tsv")}
    report: Results = []
    for panel, scope in (
        ("paragraph", "short"),
        ("candidate", "short"),
        ("raw", "raw"),
    ):
        rows = data[panel]
        n = len(rows)
        p = sum(r["final"] == "P" for r in rows)
        f = sum(r["final"] == "F" for r in rows)
        reject, pr, support, ps = design(n)
        if min(pr, ps) < 0.9:
            raise ValueError("Inadequate planned power")
        lo, hi = interval(n, p)
        decision = (
            "below" if f >= reject else "above" if n - p <= support else "unresolved"
        )
        if panel == "candidate":
            available = total = int(counts[scope + "3"]["choices"])
        else:
            total = int(counts[scope + "0"]["paragraphs"])
            available = int(counts[scope + "3"]["paragraphs"])
        report.append(
            [
                panel,
                n,
                p,
                f,
                reject,
                support,
                decision,
                round(100 * lo, 3),
                round(100 * hi, 3),
                available,
                total,
                total - available,
                *(round(100 * available * q / total, 3) for q in (p / n, lo, hi)),
                median(int(r["length"]) for r in rows),
                median(int(r["mapped"]) for r in rows),
            ]
        )
    save(
        "estimates",
        "panel n pass fail reject_at support_up_to decision pass_low pass_high available total unavailable yield_pct yield_low yield_high median_tokens median_mapped",
        report,
    )


def earlier() -> None:
    """Join earlier selections from the archived study without repeating judgments."""
    old = selected()
    prior, _ = decisions(old)
    rows: Results = [
        [c.doc, c.number, ",".join(map(str, c.edits)), prior[c.doc][7]] for c in old
    ]
    save("previous", "doc row edits final", rows)


def comparisons(data: Samples, totals: Results) -> None:
    """Count changes in either direction when the same input has a control."""
    out: Results = []
    for label in ("paragraph", "raw"):
        controls = data[label + "_control"]
        draws = data[label]
        if any(x["id"] != y["source"] for x, y in zip(controls, draws, strict=True)):
            raise ValueError("Unmatched source")
        out.append([label, *paired(controls, draws)])
        for grade in "PFU":
            subset = [
                y for x, y in zip(controls, draws, strict=True) if x["final"] == grade
            ]
            totals.append(rates(f"{label}_original_{grade}", subset))
    old = table(HERE / "previous.tsv")
    new = {r["doc"]: r for r in data["book"]}
    common = [new[o["doc"]] for o in old]
    out.append(["book", *paired(old, common)])
    totals.append(rates("same_books", common))
    totals.append(rates("first_600_books", data["book"][:600]))
    same = [(x, y) for x, y in zip(old, common, strict=True) if x["row"] == y["row"]]
    out.append(["same_paragraph", *paired([x for x, _ in same], [y for _, y in same])])
    print(
        "Books in common, same paragraph, same edits",
        len(common),
        len(same),
        sum(x["edits"] == y["edits"] for x, y in same),
    )
    save("comparisons", "panel n both_pass lost gained neither net_pp", out)


def singles_by_result(data: Samples) -> dict[str, list[Item]]:
    """Separate the location of individual errors from eligibility to generate."""
    singles = [data[f"single{i}"] for i in range(3)]
    groups = defaultdict[(str, list[Item])](list)
    groups["single_overall"] = [s for group in singles for s in group]
    for j, t in enumerate(data["paragraph"][:1000]):
        parts = [s[j] for s in singles]
        if (
            any(p["source"] != t["source"] for p in parts)
            or ",".join(p["edits"] for p in parts) != t["edits"]
        ):
            raise ValueError(t)
        labels = {p["final"] for p in parts}
        name = "failed" if "F" in labels else "unclear" if "U" in labels else "pass"
        groups["singles_" + name].append(t)
    return groups


def diagnostics(data: Samples, totals: Results) -> None:
    """Tabulate results by pre-existing exposure and individual changes."""
    groups = singles_by_result(data)
    totals.append(rates("single_overall", groups.pop("single_overall")))
    for r in table(HERE / "sample-novelty.tsv"):
        item = data[r["panel"]][int(r["draw"])]
        groups[r["panel"] + "_new_" + r["new"]].append(item)
    totals.extend(starmap(rates, sorted(groups.items())))


def main() -> None:
    """Replay tabulations offline, or refresh the prior-study extract."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--previous", action="store_true")
    if parser.parse_args().previous:
        earlier()
        return
    data = samples()
    totals = list(starmap(rates, data.items()))
    estimates(data)
    comparisons(data, totals)
    diagnostics(data, totals)
    save("results", COLUMNS, totals)


if __name__ == "__main__":
    main()
