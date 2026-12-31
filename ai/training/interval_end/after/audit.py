"""Cross-check both sets of requests and the effect of retaining particular origins."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.bridges.prefix.index import HERE
from ai.training.completion.index import Index
from ai.training.interval_end.after.panel import DEST, keep
from ai.training.interval_end.after.score import requests
from ai.training.interval_end.collect import WORK, books
from ai.training.interval_end.population import document
from ai.training.interval_end.traces import decode, joined

if TYPE_CHECKING:
    from collections.abc import Iterator

type Row = dict[str, str]


def rows(panel: str, name: str) -> Iterator[Row]:
    """Keep the large table of per-method changes on disk."""
    with (DEST / panel / (name + ".tsv")).open(encoding="utf-8") as f:
        yield from csv.DictReader(f, delimiter="\t")


def verify_generated(tab: Index, book: str) -> None:
    """Require every development continuation with z supplied by Firm to match its original ledger."""
    found = {
        (int(t["row"]), int(t["p"])): t
        for t in rows("dev", book)
        if t["mode"] == "made"
    }
    for _, case, run in joined(tab, WORK / "dev", book):
        action = case.actions.get("firm")
        if not action:
            continue
        data = found.pop((case.row, case.p))
        key = [int(data[t]) for t in ("a", "b", "z", "d")]
        a, b, z, d = key
        if (
            ([a, b] if a else [b]) != action.origin(case.given)
            or z != action.z
            or d != action.d
        ):
            raise ValueError("Different position selected")
        if run.once != [z, *decode(data["local"])] or case.direct[1] != int(
            data["before"]
        ):
            raise ValueError("Different local output")
    if found:
        raise ValueError("Additional generated position")


def verify_visible(tab: Index, book: str, pairs: set[tuple[int, int, int]]) -> None:
    """Select the co-occurring origin by direct position without using the proposal code."""
    doc = document(tab, book)
    ends = {z for _, _, z in pairs}
    found = {
        (int(t["row"]), int(t["p"])): t
        for t in rows("dev", book)
        if t["mode"] == "visible"
    }
    for row, j, prefix in doc.requests():
        z = prefix[-1]
        if z not in ends or j < 5 or prefix[-2] < 1 or not doc.alphabetic[row][j - 2]:
            continue
        line = doc.rows[row]
        candidates = []
        for p in range(max(0, j - 10), j - 2):
            if z in line[p + 1 : j - 1]:
                continue
            for a in (0, line[p - 1] if p > 0 else 0):
                b = line[p]
                if (a, b, z) in pairs:
                    candidates.append((bool(a), p, a, b))
        if candidates:
            _, p, a, b = max(candidates)
            data = found.pop((row, j))
            if [a, b, z, j - p - 1] != [int(data[t]) for t in ("a", "b", "z", "d")]:
                raise ValueError("Different observed position")
    if found:
        raise ValueError("Additional visible position")


def check_dev() -> None:
    """Compare the independent eligibility walk with the complete development ledgers."""
    tab = Index(HERE)
    pairs: set[tuple[int, int, int]] = set()
    with (WORK / "selected.tsv").open(encoding="utf-8") as f:
        for line in f:
            if not line.startswith("1\t"):
                continue
            vals = list(map(int, line.split()[4:]))
            if 2 * sum(vals[11:58:6]) >= vals[3]:
                pairs.add((vals[0], vals[1], vals[2]))
    for book in keep("dev"):
        verify_generated(tab, book)
        verify_visible(tab, book, pairs)
    print("Both development ledgers checked")


def denominators(panel: str) -> None:
    """Give the eligible books, requests and known final words."""
    retained = set(keep(panel))
    keys = (DEST / panel / "requests.tsv").read_text(encoding="utf-8").splitlines()
    known = sum(
        int(k) for s, k, _, _ in (line.split() for line in keys) if s in retained
    )
    print(
        "Books, tokens, known",
        len(retained),
        sum(n for _, b, _, n, _ in books() if b in retained),
        known,
    )


def agreement(panel: str) -> None:
    """Compare one-step hits by book, leaving ties in the third column."""
    amounts = {(r["group"], r["method"]): int(r["one"]) for r in rows(panel, "rates")}
    groups = keep(panel)
    contrasts = (
        ("pooled", "local"),
        ("pooled", "any"),
        ("start", "pooled"),
        ("start", "wrong"),
        ("copy", "local"),
    )
    for mode in ("made", "visible"):
        for a, b in contrasts:
            delta = [
                amounts.get((s + "/" + mode, a), 0)
                - amounts.get((s + "/" + mode, b), 0)
                for s in groups
            ]
            if sum(delta) != amounts[(mode, a)] - amounts[(mode, b)]:
                raise ValueError("Unaccounted book")
            print(
                mode,
                a,
                b,
                sum(delta),
                sum(n > 0 for n in delta),
                sum(n < 0 for n in delta),
                sum(n == 0 for n in delta),
                sum(delta) - max(delta),
            )


def concentration(panel: str) -> None:
    """Report sensitivity to endpoints and the cost of novel copies."""
    table = Index(HERE)
    net: dict[tuple[str, str], Counter[int]] = defaultdict(Counter)
    copied: Counter[tuple[str, str]] = Counter()
    for row in rows(panel, "moves"):
        mode, method = row["mode"], row["method"]
        win = int(row["won"])
        loss = int(row["lost"])
        if method in {"pooled", "start"}:
            net[(mode, method)][int(row["z"])] += win - loss
        if method == "copy" and int(row["novel"]):
            copied[(mode, "n")] += 1
            copied[(mode, "win")] += win
            copied[(mode, "loss")] += loss
            if row["xz"] == "0":
                copied[(mode, "both")] += 1
                copied[(mode, "two")] += win
    for key, scores in sorted(net.items()):
        top = scores.most_common(3)
        print(
            *key,
            len(scores),
            sum(n > 0 for n in scores.values()),
            [(table.words[z], n) for z, n in top],
            sum(scores.values()) - sum(n for _, n in top),
        )
    print("Novel continuations", dict(copied))


def middle(panel: str) -> None:
    """Check whether long exact runs depend on first or last pages."""
    extent = {name: n for _, name, n, _, _ in books()}
    summary: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    for trial in requests(panel):
        row = int(trial.data["row"])
        n = extent[trial.book]
        if 0 not in trial.ref:
            category = "middle" if n <= 10 * row < 9 * n else "edges"
            t = summary[(trial.data["mode"], category)]
            t["n"] += 1
            for method in ("local", "pooled", "start"):
                for k in (1, 2, 5):
                    t[method + str(k)] += trial.exact(method, k)
            if trial.exact("start", 5) and row == 0:
                t["first paragraph"] += 1
    for key, data in sorted(summary.items()):
        print(*key, dict(data))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("panel", choices=("dev", "next", "later"))
    chosen = p.parse_args().panel
    if chosen == "dev":
        check_dev()
    denominators(chosen)
    agreement(chosen)
    concentration(chosen)
    middle(chosen)
