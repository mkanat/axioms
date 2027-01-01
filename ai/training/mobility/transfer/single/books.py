"""Test fixed reciprocal Brown transfers on disjoint book and word panels."""

from __future__ import annotations

import sys
from collections import Counter
from functools import cache
from pathlib import Path
from typing import NamedTuple

from ai.training.corpus.overlap import excluded

from .common import Pair, Use, choices, frequency, novelty, record, save, table, train
from .encode import BASE, HERE, digest
from .outcomes import attach, numbers, write
from .power import design, tail
from .review import ballots

BOOKS = Path("tmp/symbols/pg19")
EXAMPLES = [("dog", "cat"), ("jumped", "leaped"), ("fence", "wall")]


class Rule(NamedTuple):
    """An unordered pair with two symmetric training scores."""

    near: Pair
    joint: Pair
    tier: str
    stage: str


def fraction(p: Pair) -> float:
    """Measure intersection over union."""
    return p.shared / (p.left + p.right - p.shared) if p.left + p.right else 0.0


def examples() -> list[Rule]:
    """Score the three externally supplied pairs, regardless of support."""
    words = {w for pair in EXAMPLES for w in pair}
    single = {w: set() for w in words}
    joint = {w: set() for w in words}
    for line in (BASE / "train.txt").read_text().splitlines():
        row = line.casefold().split()
        for i, w in enumerate(row):
            if w not in words:
                continue
            if i:
                single[w].add((row[i - 1], 1))
            if i + 1 < len(row):
                single[w].add((row[i + 1], -1))
            if 0 < i < len(row) - 1:
                joint[w].add((row[i - 1], row[i + 1]))
    out = []
    for a, b in EXAMPLES:
        p, q = (
            Pair(a, b, len(d[a]), len(d[b]), len(d[a] & d[b])) for d in (single, joint)
        )
        out.append(Rule(p, q, "example", "books"))
    return out


@cache
def rules() -> list[Rule]:
    """Split unordered pairs before observing any held positions."""
    found = []
    for (a, m), p in choices("near").items():
        b = p.b
        if m != "union" or a >= b or min(frequency()[a], frequency()[b]) < 20:
            continue
        q = choices("joint").get((a, m))
        if not q or q.b != b or q.shared < 5:
            continue
        if any(
            (b, m) not in choices(rep) or choices(rep)[(b, m)].b != a
            for rep in ("near", "joint")
        ):
            continue
        strong = fraction(p) >= 0.2 and fraction(q) >= 0.075
        found.append(
            ("strong" if strong else "other", digest("replicate/" + a + "/" + b), p, q)
        )
    out = []
    num = Counter()
    for tier, _, p, q in sorted(found):
        stage = "books" if num[tier] % 2 == 0 else "replica"
        out.append(Rule(p, q, tier, stage))
        num[tier] += 1
    return out + examples()


def put_maps() -> None:
    """Store all eligible word pairs and the illustration."""
    out = []
    for p, q, tier, stage in rules():
        out.append(
            [
                stage,
                tier,
                p.a,
                p.b,
                frequency().get(p.a, 0),
                frequency().get(p.b, 0),
                p.left,
                p.right,
                p.shared,
                round(fraction(p), 6),
                q.left,
                q.right,
                q.shared,
                round(fraction(q), 6),
            ]
        )
    write(
        "book-maps",
        "stage tier a b n_a n_b left right shared jaccard joint_a joint_b joint_shared joint_jaccard",
        out,
    )


def books(stage: str) -> list[str]:
    """Separate held books by partition and apply the declared exclusions."""
    data = table(BOOKS / "books.tsv")
    if stage == "books":
        banned = excluded("dev") | excluded("test")
        return [
            r["id"]
            for r in data
            if r["split"] in {"test", "dev"} and r["id"] not in banned
        ]
    after = []
    n = 0
    for r in data:
        if r["split"] == "train":
            if n >= 200_000_000:
                after.append(r["id"])
            n += int(r["tokens"])
    ordered = sorted(after, key=lambda x: digest("next-book/" + x))
    if stage == "retest":
        return ordered[1000:2000]
    return ordered[:1000]


def selected() -> dict[str, Pair]:
    """Retest the best supported successes as individual hypotheses."""
    votes = ballots("books")
    items = attach("books", votes)
    ranks = []
    for a in sorted({r["a"] for r in items if r["check"] != "example"}):
        n, p, *_ = numbers([r for r in items if r["a"] == a])
        if n >= 20 and p * 100 >= 95 * n:
            ranks.append((-p, n - p, digest("repeat/" + a), a))
    return {a: choices("near")[(a, "union")] for *_, a in sorted(ranks)[:3]}


def survivor() -> list[Pair]:
    """Recover every chosen word pair from the small surviving cell."""
    return [
        Pair(r["a"], r["b"], int(r["size_a"]), int(r["size_b"]), int(r["shared"]))
        for r in table(HERE / "grid.tsv")
        if r["check"] == "near-74"
    ]


def mapping(stage: str) -> dict[str, tuple[str, Pair]]:
    """Freeze the proposals before selecting any book positions."""
    result = {}
    for p, _, tier, panel in rules():
        if stage == panel or (stage == "retest" and tier == "example"):
            result[p.a] = (tier, p)
            result[p.b] = (tier, Pair(p.b, p.a, p.right, p.left, p.shared))
    if stage == "retest":
        for p in survivor():
            result[p.a] = ("cell", p)
    if stage == "replica":
        for a, p in selected().items():
            if a in result:
                raise ValueError("reused source")
            result[a] = ("repeat-" + a, p)
    return result


def sources(stage: str, seen: set[str]) -> dict[str, list[Use]]:
    """Take one eligible placement per book and source by digest."""
    fixed = mapping(stage)
    uses = {a: [] for a in fixed}
    num = Counter()
    counts = {a: Counter() for a in fixed}
    titles = books(stage)
    num["books"] = len(titles)
    if len(titles) != len(set(titles)):
        raise ValueError("repeated book")
    for doc in titles:
        chosen = {}
        for j, line in enumerate(
            (BOOKS / "parts" / doc).read_text(encoding="utf-8").splitlines()
        ):
            num["rows"] += 1
            tokens = tuple(line.split())
            if (
                not 6 <= len(tokens) <= 45
                or not tokens[0][0].isupper()
                or tokens[-1] not in {".", "!", "?"}
            ):
                continue
            lower = tuple(s.casefold() for s in tokens)
            k = digest(" ".join(lower))
            if k in seen or lower in train().sentences:
                continue
            seen.add(k)
            num["eligible_rows"] += 1
            for i in range(1, len(tokens) - 1):
                a = lower[i]
                if not a.isalpha():
                    continue
                num["internal_alpha"] += 1
                if a not in fixed:
                    continue
                num["mapped"] += 1
                u = Use(doc, j, i, tokens)
                label = novelty(u, fixed[a][1].b)
                counts[a][label] += 1
                if label not in {"1", "2"}:
                    continue
                num["new"] += 1
                if a not in chosen or u.code() < chosen[a].code():
                    chosen[a] = u
        for a, u in chosen.items():
            uses[a].append(u)
    print(stage, num)
    write(
        stage + "-coverage",
        "a b tier seen separate one two books",
        [
            [
                a,
                p.b,
                tier,
                *(counts[a][k] for k in ("seen", "0", "1", "2")),
                len(uses[a]),
            ]
            for a, (tier, p) in fixed.items()
        ],
    )
    write(stage + "-counts", "key n", [[k, v] for k, v in num.items()])
    return uses


def packet(stage: str, groups: dict[str, list[tuple[Use, Pair]]]) -> None:
    """Anonymize and interleave 100 unmodified controls per panel."""
    shown = {}
    controls = {}
    rows = []
    for name, data in groups.items():
        for u, p in data:
            rows.append(record(name, stage, u, p, shown))
            text = u.display(p.a)
            controls[digest(text)[:20]] = text
    ids = sorted(
        controls.keys() - shown.keys(), key=lambda k: digest(stage + "/unchanged/" + k)
    )[:100]
    (HERE / f"{stage}-controls.txt").write_text("".join(k + "\n" for k in ids))
    shown.update({k: controls[k] for k in ids})
    save(stage, rows, shown, max(1, (len(shown) + 399) // 400))


def discovery(seen: set[str]) -> None:
    """Review one position in every qualifying book for each source."""
    put_maps()
    uses = sources("books", seen)
    fixed = mapping("books")
    groups = {}
    for a, items in uses.items():
        tier, p = fixed[a]
        groups.setdefault(tier, []).extend((u, p) for u in items)
    packet("books", groups)


@cache
def threshold(total: int) -> tuple[int, int, float, int, float]:
    """Require good power to detect either 10% failures or only 1% nonpasses."""
    n = min(total, 100)
    if not n:
        raise ValueError("empty inventory")
    while True:
        k, p = design(total, n, 10, 10)
        null = (total + 19) // 20
        # Reject in favor of high reliability at <= lo nonpasses.
        lo, hi = -1, n
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if (1 - tail(total, null, n, mid + 1)) * 200 <= 1:
                lo = mid
            else:
                hi = mid
        power = 1 - tail(total, total // 100, n, lo + 1)
        if 10 * min(p, power) >= 9:
            return n, k, float(p), lo, float(power)
        if n == total:
            raise ValueError("census should decide")
        n = min(total, n + 50)


def replication() -> None:
    """Apply the frozen procedure on fresh books with fresh or repeated pairs."""
    seen = set()
    sources("books", seen)
    pool = sources("replica", seen)
    fixed = mapping("replica")
    raw: dict[str, list[tuple[Use, Pair]]] = {}
    for a, items in pool.items():
        tier, p = fixed[a]
        for label in (
            ["all", "strong"]
            if tier == "strong"
            else ["all"]
            if tier == "other"
            else [tier]
        ):
            raw.setdefault(label, []).extend((u, p) for u in items)
    groups = {}
    plans = []
    for label, r in raw.items():
        r.sort(key=lambda t, k=label: digest("replica/" + k + "/" + t[0].code()))
        if not r:
            continue
        n, k, power, g, good = threshold(len(r))
        groups[label] = r[:n]
        plans.append([label, len(r), n, k, round(power, 6), g, round(good, 6)])
    write(
        "replica-plan", "check inventory n reject_at power10 support_at power01", plans
    )
    packet("replica", groups)


def summarize(stage: str) -> None:
    """Report every direction, its uncertainty and aggregate sensitivity."""
    votes = ballots(stage)
    items = attach(stage, votes)
    print(
        "controls",
        Counter(
            votes[k]["final"]
            for k in (HERE / f"{stage}-controls.txt").read_text().split()
        ),
    )
    print("disagreements", sum(v["a"] != v["b"] for v in votes.values()), len(votes))
    groups = {
        k: [r for r in items if r["check"] == k]
        for k in sorted({r["check"] for r in items})
    }
    if stage == "books":
        groups["all"] = groups["other"] + groups["strong"]
    entries = []
    for key, group in groups.items():
        sources_here = sorted({r["a"] for r in group})
        for a in ["*", *sources_here]:
            rows = group if a == "*" else [q for q in group if q["a"] == a]
            docs = {r["doc"] for r in rows}
            non = {r["a"] for r in rows}
            omit_docs = (
                [numbers([r for r in rows if r["doc"] != d])[-1] for d in docs]
                if len(docs) > 1
                else []
            )
            omit_a = (
                [numbers([r for r in rows if r["a"] != w])[-1] for w in non]
                if len(non) > 1
                else []
            )
            entries.append(
                [
                    key,
                    a,
                    "*" if a == "*" else rows[0]["b"],
                    *numbers(rows),
                    sum(r["agreed"] == "PP" for r in rows),
                    len(docs),
                    len(non),
                    min(omit_docs, default="-"),
                    max(omit_docs, default="-"),
                    min(omit_a, default="-"),
                    max(omit_a, default="-"),
                    *numbers([r for r in rows if r["novelty"] == "2"])[:4],
                ]
            )
    write(
        stage + "-results",
        "check a b n pass fail uncertain both_fail rate both_pass docs sources omit_doc_min omit_doc_max omit_a_min omit_a_max both_n both_p both_f both_u",
        entries,
    )


def retest() -> None:
    """Replicate two exploratory discoveries with fixed choices, in new books."""
    seen = set()
    for stage in ("books", "replica"):
        sources(stage, seen)
    uses = sources("retest", seen)
    fixed = mapping("retest")
    groups = {}
    for a, items in uses.items():
        tier, p = fixed[a]
        groups.setdefault(tier, []).extend((u, p) for u in items)
    packet("retest", groups)


if __name__ == "__main__":
    if sys.argv[1] == "discovery":
        discovery(set())
    elif sys.argv[1] == "replicate":
        replication()
    elif sys.argv[1] == "retest":
        retest()
    elif sys.argv[1] == "score":
        summarize(sys.argv[2] if len(sys.argv) > 2 else "books")
    else:
        raise SystemExit(
            "Use discovery, replicate, retest or score [books|replica|retest]."
        )
