"""Measure answer corrections, including paired judgments under fixed proposals."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.inquiries.data import SPLITS, fold
from ai.training.inquiries.issue import digest, verify
from ai.training.inquiries.reciprocal.axis import first
from ai.training.inquiries.reciprocal.decision import Trial, choose
from ai.training.inquiries.reciprocal.rows import HOME
from ai.training.inquiries.reciprocal.run import check, seal
from ai.training.inquiries.score import (
    evaluate,
    present,
    questions,
    table,
)

if TYPE_CHECKING:
    from ai.training.inquiries.data import Prompt, Words
    from ai.training.inquiries.score import Gold, Tables, Tally


def trial(
    text: tuple[list[str], int, dict[str, str], dict[str, int]], q: Prompt
) -> Trial:
    """Reverse the issued binary flags and check their counts at every prompt."""
    raw, b, flags, counts = text
    answer = tuple(raw)
    if first(fold(q.passage), fold(answer)) != b:
        raise ValueError("Wrong origin")
    exact: dict[str, tuple[bool, ...]] = {}
    for k, bits in flags.items():
        if (
            len(bits) != len(q.question) + 1
            or set(bits) - {"0", "1"}
            or counts[k] != bits.count("1")
        ):
            raise ValueError("Invalid evidence")
        exact[k] = tuple(x == "1" for x in bits)
    return Trial(answer, b, exact, counts)


def scopes(q: Prompt, g: Gold, a: Trial, b: Trial) -> tuple[str, ...]:
    """Identify matched subsets without looking at the two methods' accuracy."""
    x, y = fold(a.answer), fold(b.answer)
    scopes = ["all"]
    if not x or not y:
        return tuple(scopes)
    p = fold(q.passage)
    scopes.extend(("two", "available" if g.answers else "unsupported"))
    if len(x) == len(y):
        scopes.append("equal_width")
    else:
        scopes.append("unequal_width")
    left = a.begin
    right = b.begin
    if min(left, right) < 0:
        raise ValueError("Missing answer position")
    if left == right:
        scopes.append("same_left")
    elif left + len(x) == right + len(y):
        scopes.append("same_right")
    if max(left, right) >= min(left + len(x), right + len(y)):
        scopes.append("separate")
    else:
        scopes.append("overlap")
    single = first(p[left + 1 :], x) < 0 and first(p[right + 1 :], y) < 0
    if single:
        scopes.append("unique")
    hidden = not (present(fold(q.question), x) or present(fold(q.question), y))
    if hidden:
        scopes.append("absent")
    if hidden and single and len(x) == len(y):
        scopes.append("controlled")
    return tuple(scopes)


def count(tag: str, old: Trial, new: Trial, g: Gold, answer: Words) -> Tally:
    """Separate cases where one available choice would solve the question."""
    k = "supply" if tag in {"reciprocal", "two"} else tag
    x = old.answer
    y = new.answer
    ca = bool(x and x in g.answers)
    cb = bool(y and y in g.answers)
    chose = bool(answer and answer != x)
    if answer not in {x, y}:
        raise ValueError("Unexpected offer")
    tie = old.counts[k] == new.counts[k]
    if answer != x and not x:
        raise ValueError("Abstention changed")
    return Counter(
        {
            "n": 1,
            "changed": int(chose),
            "ties": int(tie),
            "only_first": int(ca and not cb),
            "only_second": int(cb and not ca),
            "neither": int(not ca and not cb),
            "both": int(ca and cb),
            "first_score": old.counts[k],
            "second_score": new.counts[k],
            "win_exact": int(chose and cb and not ca),
            "lose_exact": int(chose and ca and not cb),
            "permitted": int(ca != cb and bool(x and y)),
            "prefer_correct": int(
                ca != cb and bool(x and y) and not tie and (cb == chose)
            ),
            "prefer_wrong": int(
                ca != cb and bool(x and y) and not tie and (cb != chose)
            ),
            "tie_possible": int(ca != cb and bool(x and y) and tie),
        }
    )


def extra(split: str, methods: tuple[str, ...]) -> None:
    """Compare the same proposals under closer matches and article signs."""
    folder = HOME / split
    totals: Tables = defaultdict(Counter)
    pages: Tables = defaultdict(Counter)
    with (folder / "counts.jsonl").open(encoding="utf-8") as f:
        for (q, g, replies), row in zip(
            questions(folder, split, methods), f, strict=True
        ):
            u, v = json.loads(row)
            old, new = trial(u, q), trial(v, q)
            if choose(old, new) != replies:
                raise ValueError("Counts disagree with issued result")
            groups = scopes(q, g, old, new)
            for tag, w in replies.items():
                if tag in {"original", "alternative", "two"}:
                    continue
                c = count(tag, old, new, g, w)
                for group in groups:
                    totals[(group, tag)].update(c)
                    pages[(group, tag, str(g.article))].update(c)
    for k, c in pages.items():
        v = totals[k[:-1]]
        delta = c["win_exact"] - c["lose_exact"]
        v["articles"] += 1
        v["up_exact"] += int(delta > 0)
        v["down_exact"] += int(delta < 0)
        v["max_exact"] = max(delta, v.get("max_exact", delta))
        v["min_exact"] = min(delta, v.get("min_exact", delta))
    for v in totals.values():
        if (
            v["permitted"]
            != v["prefer_correct"] + v["prefer_wrong"] + v["tie_possible"]
        ):
            raise ValueError(
                "Conditional counts do not partition the eligible comparisons"
            )
    table(folder / "conditions.tsv", totals, ("group", "method"))


def run(split: str) -> None:
    """Score only complete ledgers that agree on every answer."""
    folder = HOME / split
    check(folder / "issued.sha256")
    methods = verify(folder, split)
    pairs = (
        *((k, "original") for k in methods if k != "original"),
        *(("reciprocal", k) for k in methods if k not in {"original", "reciprocal"}),
    )
    evaluate(folder, split, pairs)
    extra(split, methods)
    seal(
        (folder / "issued.sha256", folder / "scored.sha256", folder / "conditions.tsv"),
        folder / "reported.sha256",
    )
    print(split, digest(folder / "reported.sha256"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=SPLITS)
    run(parser.parse_args().split)
