"""Separate temporary removal from final omission when rewriting the whole row."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.questions.family import fold
from ai.training.questions.insertions import remove, site
from ai.training.questions.panel import HERE, WORK
from ai.training.questions.run import Observations
from ai.training.questions.score import scores
from ai.training.questions.sense import collect, display, report
from ai.training.questions.support_score import read

if TYPE_CHECKING:
    from ai.training.questions.panel import Words
    from ai.training.questions.sense import Row


def omitted(source: Words, target: Words, p: int) -> Words:
    """Omit exactly the restored occurrence, even if the same word appears elsewhere."""
    j = p - 1 if source[-1] == "?" else p + 1
    if source[p] != target[j]:
        raise ValueError("Expected the restored Mass at the corresponding location")
    return (*target[:j], *target[j + 1 :])


def proposals() -> list[Row]:
    """Take all changes of prediction involving exactly one actual removal."""
    observations = read()
    selected = {t for t, e in observations.items() if e.supported and e.preferred}
    book = Observations("full")
    items = []
    counts = Counter[tuple[str, str]]()
    with (WORK / "full-support.tsv").open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            d = r["direction"]
            s = fold(tuple(r["source"].split()))
            p = site(s, book, selected)
            if not p:
                continue
            counts[(d, "sites")] += 1
            n = remove(s, p, selected, once=False) - p
            counts[(d, "actual")] += n > 0
            if n != 1:
                continue
            counts[(d, "one")] += 1
            if r["earlier"] == r["combined"]:
                continue
            counts[(d, "different")] += 1
            shortened = omitted(s, tuple(r["combined"].split()), p)
            r["base"] = r["earlier"]
            r["swap"] = r["combined"]
            r["origin"] = " ".join(shortened)
            r["role"] = "changed"
            r["term"] = s[p]
            if r["origin"] in {r["base"], r["swap"]}:
                raise ValueError("Non-distinct alternatives")
            items.append(r)
    print("One removal", counts)
    return items


def describe(cases: list[Row]) -> None:
    """Count both successful forms and the common losses caused by dropping a word."""
    originals = {q.row["uid"]: q for q in scores("support")}
    groups: dict[tuple[str, str], list[Row]] = defaultdict(list)
    for r in cases:
        for key in ("*", r["term"]):
            groups[(r["direction"], key)].append(r)
    with (HERE / "omission-words.tsv").open("w", encoding="utf-8", newline="") as out:
        writer = csv.writer(out, delimiter="\t", lineterminator="\n")
        writer.writerow(
            (
                "task",
                "word",
                "cases",
                "earlier",
                "restored",
                "omitted",
                "both",
                "restored_only",
                "omitted_only",
                "form_loss",
                "meaning_loss",
                "mixed",
                "agreed_writing",
                "exact_writing",
                "earlier_form",
                "restored_form",
                "omitted_form",
            )
        )
        for (task, word), rows in sorted(groups.items()):
            old = kept = lost = both = form = meaning = 0
            for r in rows:
                a, b = r["a"], r["b"]
                old += a[0] == b[0] == "2"
                keep = a[1] == b[1] == "2"
                omit = a[2] == b[2] == "2"
                kept += keep
                lost += omit
                both += keep and omit
                form += keep and a[2] == b[2] == "0"
                meaning += keep and a[2] == b[2] == "1"
            writer.writerow(
                (
                    task,
                    word,
                    len(rows),
                    old,
                    kept,
                    lost,
                    both,
                    kept - both,
                    lost - both,
                    form,
                    meaning,
                    kept - both - form - meaning,
                    sum(originals[r["uid"]].accepted for r in rows),
                    sum(originals[r["uid"]].matches("combined") for r in rows),
                    *(
                        sum("0" not in {r["a"][i], r["b"][i]} for r in rows)
                        for i in range(3)
                    ),
                )
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--collect", action="store_true")
    group.add_argument("--score", action="store_true")
    args = parser.parse_args()
    sample = proposals()
    if args.collect:
        collect(sample, "omission")
    if args.score or args.collect:
        report(sample, "omission")
        describe(sample)
    else:
        display(sample, "omission")
