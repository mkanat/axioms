"""Join sealed verdicts to answers in a separate pass, then report both outcomes."""

from __future__ import annotations

import argparse
import csv
from typing import TYPE_CHECKING

from ai.training.inquiries.data import ROOT, SPLITS
from ai.training.inquiries.issue import answers, verify
from ai.training.inquiries.score import evaluate, table
from ai.training.inquiries.silence import counts, pairs
from ai.training.inquiries.silence.gates import METHODS
from ai.training.inquiries.silence.issue import HOME, WRITERS, confirm, links, receipt

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.inquiries.score import Tables
    from ai.training.inquiries.silence.pairs import Groups


def measure(split: str) -> None:
    """Score permission independently of answer words."""
    base = HOME / split
    rows = pairs.group(pairs.cases(split))
    a = base / "permissions.tsv"
    b = base / "comparisons.tsv"
    c = base / "balance.tsv"
    fields = ("group", "method")
    table(a, pairs.permission(rows), fields)
    table(b, pairs.pairs(rows), fields)
    table(c, counts.score(rows, answers=False), fields)
    receipt(
        (base / "checks.sha256", ROOT / split / "gold.jsonl", a, b, c),
        base / "reported.sha256",
    )


def groups(folder: Path, split: str) -> Groups:
    """Verify every declined answer and the unchanged words of each other answer."""
    if set(verify(folder, split)) != set(METHODS):
        raise ValueError("Unexpected methods")
    streams = {k: answers(folder / f"{k}.jsonl") for k in METHODS}
    out: Groups = {}
    for q, g, t in pairs.cases(split):
        key = g.article, g.row
        written = {k: next(v) for k, v in streams.items()}
        for method, w in written.items():
            want = () if t.refusals[method] else written["all"]
            if w != want:
                raise ValueError((method, "Replayed answer differs"))
        result = pairs.Question(q.question[0].casefold(), g.answers, t, written["all"])
        out.setdefault(key, []).append(result)
    if any(next(v, None) is not None for v in streams.values()):
        raise ValueError("Extra answers")
    return out


def check(folder: Path, totals: Tables) -> None:
    """Reconcile matched refusal counts with the ordinary paired outcomes."""
    with (folder / "pairs.tsv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if r["group"] == "all" and r["baseline"] == "all":
                c = totals[("passage", r["method"])]
                for name, field in (
                    ("win_through", "gains"),
                    ("lose_through", "losses"),
                    ("changed", "refused"),
                ):
                    if int(r[name]) != c[field]:
                        raise ValueError((name, c[field], r[name]))


def apply(split: str, writer: str) -> None:
    """Charge for each wrong answer and every missed opportunity, including abstentions."""
    folder = HOME / split / writer
    confirm(links(split, writer), folder / "filtered.sha256")
    target = folder / "balance.tsv"
    rows = groups(folder, split)
    totals = counts.score(rows, answers=True)
    table(target, totals, ("group", "method"))
    comparisons = tuple((m, "all") for m in METHODS if m != "all")
    evaluate(folder, split, comparisons)
    check(folder, totals)
    receipt(
        (folder / "filtered.sha256", folder / "scored.sha256", target),
        folder / "reported.sha256",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=SPLITS)
    parser.add_argument("--writer", choices=WRITERS, action="append")
    args = parser.parse_args()
    if args.writer:
        for method in args.writer:
            apply(args.split, method)
    else:
        measure(args.split)
