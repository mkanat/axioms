"""Keep the proposal fixed and ask which new sides were seen for A alone."""

from __future__ import annotations

import sys
from collections import Counter, defaultdict
from hashlib import sha256
from typing import TYPE_CHECKING

from ai.training.mobility.transfer.single.books import BOOKS
from ai.training.mobility.transfer.single.common import Use, table
from ai.training.mobility.transfer.single.outcomes import paired
from ai.training.mobility.transfer.single.review import collect

from .place import HERE, Panel, choices, packet, read_train, titles
from .score import export, rates, voted

if TYPE_CHECKING:
    from .place import Sides


def group(e: Sides, a: str, b: str, lhs: str, rhs: str) -> str:
    """Check whether either signed neighbor occurs with A alone."""
    conflict = (lhs in e.before[a] and lhs not in e.before[b]) or (
        rhs in e.after[a] and rhs not in e.after[b]
    )
    return "A-only" if conflict else "neither"


def initial(exposure: Sides) -> None:
    """Classify the earlier designated uses without changing their ballots."""
    by_book: dict[str, list[dict[str, str]]] = defaultdict(list)
    for q in table(HERE / "questions.tsv"):
        if q["millions"] == "100":
            by_book[q["doc"]].append(q)
    out: list[list[str | int | float]] = []
    for doc, records in by_book.items():
        lines = (BOOKS / "parts" / doc).read_text(encoding="utf-8").splitlines()
        for q in records:
            t = lines[int(q["row"])].split()
            i = int(q["index"])
            out.append(
                [
                    q["id"],
                    q["group"],
                    group(exposure, q["a"], q["b"], t[i - 1], t[i + 1]),
                ]
            )
    export("local-initial", "id group sides", out)


def place(
    panel: Panel, doc: str, j: int, t: tuple[str, ...], counts: Counter[str]
) -> None:
    """Retain the first left or right discrepancy and first use without one."""
    e = panel.exposure
    for i in range(1, len(t) - 1):
        a = t[i]
        if not a.isalpha() or not a.islower():
            continue
        counts["slots"] += 1
        if a not in panel.rule:
            continue
        counts["mapped"] += 1
        b = panel.rule[a].b
        if not e.novel(b, t[i - 1], t[i + 1]):
            continue
        label = group(e, a, b, t[i - 1], t[i + 1])
        counts[label] += 1
        u = Use(doc, j, i, t)
        code = u.code()
        key = (label, doc)
        if key not in panel.questions or panel.questions[key][0] > code:
            panel.questions[key] = code, u


def prepare() -> None:
    """Take every book with a usable position under each of the two conditions."""
    maps = {k: choices(k) for k in (1, 10, 100)}
    seen, ex = read_train(maps)
    e = ex[100]
    initial(e)
    fresh = set(titles(4000, 5000))
    panel = Panel(100, maps[100], e)
    counts = Counter()
    for doc in titles(2000, 5000):
        for j, line in enumerate(
            (BOOKS / "parts" / doc).read_text(encoding="utf-8").splitlines()
        ):
            t = tuple(line.split())
            if (
                not 6 <= len(t) <= 45
                or not t[0][0].isupper()
                or t[-1] not in {".", "!", "?"}
            ):
                continue
            k = sha256(" ".join(t).encode()).digest()
            if k in seen:
                continue
            seen.add(k)
            if doc not in fresh:
                continue
            counts["rows"] += 1
            place(panel, doc, j, t, counts)
    print(counts)
    export("local-coverage", "key n", [[k, v] for k, v in counts.items()])
    shown = {}
    controls = {}
    with (HERE / "local.tsv").open("w", encoding="utf-8") as f:
        print("millions\tgroup\tdoc\trow\tindex\ta\tb\tshared\tunion\tnew\tid", file=f)
        f.writelines(panel.export(shown, controls))
    packet(shown, controls, stage="local", n=100)


def priority(q: dict[str, str]) -> str:
    """Recover the same digest without needing the original paragraph."""
    return Use(q["doc"], int(q["row"]), int(q["index"]), ()).code()


def report() -> None:
    """Keep the original and filtered answers, and cross every common book."""
    sides = {
        (q["id"], q["group"]): q["sides"] for q in table(HERE / "local-initial.tsv")
    }
    prior = [
        q | {"test": sides[(q["id"], q["group"])]}
        for q in voted()
        if q["millions"] == "100"
    ]
    fresh = [q | {"test": q["group"]} for q in voted("local")]
    out = []
    changes = []
    for k in ("source", "book", "both"):
        for c in ("A-only", "neither"):
            sub = [r for r in prior if r["group"] == k and r["test"] == c]
            out.append(["initial", k, c, *rates(sub)])
    for k, data, key in (
        ("primary", fresh, "doc"),
        ("same_pair", prior, "a"),
        ("same_pair", fresh, "a"),
    ):
        inventory = "fresh" if data is fresh else "initial"
        by_group = []
        for c in ("A-only", "neither"):
            by_group.append(
                {
                    q[key]: q
                    for q in sorted(data, key=priority, reverse=True)
                    if q["test"] == c
                }
            )
        a, b = by_group
        common = sorted(a.keys() & b.keys())
        left, right = [a[t] for t in common], [b[t] for t in common]
        changes.append(
            [
                inventory,
                k,
                *paired(left, right),
                sum(x["a"] == y["a"] for x, y in zip(left, right, strict=True)),
            ]
        )
        for c, subset in (("A-only", left), ("neither", right)):
            out.append([inventory, k, c, *rates(subset)])
    first = list(
        {q["doc"]: q for q in sorted(fresh, key=priority, reverse=True)}.values()
    )
    for title, all_use in [("all", fresh), ("first", first)]:
        for label in ("either", "A-only", "neither"):
            subset = [q for q in all_use if label == "either" or q["test"] == label]
            out.append(["fresh", title, label, *rates(subset)])
    export(
        "local-results",
        "panel unit condition n pass fail unsure both_fail rate both_pass docs words omit_low omit_high",
        out,
    )
    export(
        "local-changes",
        "panel match n both lost gained neither net_pp same_word",
        changes,
    )


if __name__ == "__main__":
    if "prepare" in sys.argv:
        prepare()
    else:
        if "collect" in sys.argv:
            collect("local", HERE)
        report()
