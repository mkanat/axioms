"""Place an inserted word on either side of a returning mover or leave it out."""

from __future__ import annotations

import argparse
import csv
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.corpus.encyclopedia import tokenize
from ai.training.questions.conditions import Restrictions
from ai.training.questions.confirm import excluded
from ai.training.questions.discover import PREFIX, rows
from ai.training.questions.families import Family, read
from ai.training.questions.family import fold
from ai.training.questions.insert_score import previous_groups
from ai.training.questions.insertions import site
from ai.training.questions.panel import HERE, WORK, eligible, pool
from ai.training.questions.run import Observations
from ai.training.questions.sense import OPTIONS, collect, display, report
from ai.training.questions.separate import other_form
from ai.training.questions.support_score import read as inventory

if TYPE_CHECKING:
    from ai.training.questions.panel import Words
    from ai.training.questions.sense import Row

type Counts = Counter[tuple[str, str, str]]


def observe(book: Observations, terms: set[str], heads: set[str]) -> Counts:
    """Hold A fixed and record Z both independently and next to H."""
    data: Counts = Counter()
    for s, _ in rows(".", "full"):
        for i in range(1, min(PREFIX + 1, len(s) - 1)):
            if s[:i] not in book.openings:
                continue
            if s[i] in terms:
                data[(s[i], "", "start")] += 1
            if i + 2 < len(s):
                if s[i] in heads and s[i + 1] in terms:
                    data[(s[i + 1], s[i], "left")] += 1
                if s[i + 1] in heads and s[i] in terms:
                    data[(s[i], s[i + 1], "right")] += 1
    for (z, h, side), n in list(data.items()):
        if h:
            data[(z, "", side)] += n
    return data


def counts() -> Counts:
    """Read all position counts, with missing entries assigned zero."""
    with (HERE / "slots-counts.tsv").open(encoding="utf-8", newline="") as f:
        return Counter(
            {
                (r["word"], r["head"], r["side"]): int(r["count"])
                for r in csv.DictReader(f, delimiter="\t")
            }
        )


def choices(z: str, h: str, data: Counts) -> dict[str, str]:
    """Compare the two positions of H. Require two absences for omission."""
    left = data[(z, h, "left")]
    right = data[(z, h, "right")]
    unobserved = not left + right
    missing = not data[(z, "", "start")]
    pooled = "swap" if data[(z, "", "right")] > data[(z, "", "left")] else "base"
    local = "swap" if right > left else "base"
    position = pooled if unobserved else local
    return {
        "pooled": pooled,
        "local": local,
        "position": position,
        "absent_pair": "origin" if unobserved else position,
        "absent_start": "origin" if missing else position,
        "combined": "origin" if unobserved and missing else position,
    }


def options(s: Words, p: int, tests: Restrictions) -> dict[str, str]:
    """Apply the earlier family decision to each candidate independently."""
    h, a, z, b = s[0], s[1:p], s[p], s[p + 1 : -1]
    possibilities = {
        "base": (*a, h, z, *b, "."),
        "swap": (*a, z, h, *b, "."),
        "origin": (*a, h, *b, "."),
    }
    return {
        key: " ".join(
            tests.choices(s, seq, other_form(s, seq, tests.family))["realigned"]
        )
        for key, seq in possibilities.items()
    }


def draw() -> list[Row]:
    """Take every qualifying question from unused components, keeping source labels."""
    table = inventory()
    terms = {t for t, e in table.items() if e.supported and e.preferred}
    book = Observations("full")
    heads = book.mobile - book.ends - {book.add}
    data = observe(book, terms, heads)
    tests = Restrictions(Family(read(), book.usage))
    used = previous_groups() | excluded(("insert", "support"))
    selected = []
    for split in ("test", "dev"):
        for q in pool(split)["tell"]:
            s = fold(q.text)
            p = site(s, book, terms)
            if q.group in used or s[0] not in heads or not p:
                continue
            proposals = options(s, p, tests)
            if len(set(proposals.values())) != len(OPTIONS):
                raise ValueError("Proposals must be distinct")
            selected.append(
                {
                    "uid": q.uid,
                    "direction": "tell",
                    "owner": q.owner,
                    "component": q.group,
                    "source": " ".join(q.text),
                    "role": split,
                    "term": s[p],
                    "head": s[0],
                    **proposals,
                    **choices(s[p], s[0], data),
                }
            )
    if len(selected) != 1045 or len({r["component"] for r in selected}) != len(
        selected
    ):
        raise ValueError("Unexpected or duplicate components")
    with (HERE / "slots-counts.tsv").open("w", encoding="utf-8", newline="") as out:
        writer = csv.writer(out, delimiter="\t", lineterminator="\n")
        writer.writerow(("word", "head", "side", "count"))
        for k, v in sorted(data.items()):
            writer.writerow((*k, v))
    return selected


def demonstrate(sentences: list[str]) -> None:
    """Show the positions responsible for an individual decision."""
    data = counts()
    table = inventory()
    terms = {t for t, e in table.items() if e.supported and e.preferred}
    book = Observations("full")
    heads = book.mobile - book.ends - {book.add}
    tests = Restrictions(Family(read(), book.usage))
    for text in sentences:
        print(text)
        s = fold(tuple(tokenize(text).split()))
        if not eligible(s) or s[0] not in heads or s[-1] != "?":
            print("—")
            continue
        p = site(s, book, terms)
        if not p:
            print("—")
            continue
        h, z = s[0], s[p]
        print(z, "after opening", data[(z, "", "start")])
        for k in ("left", "right"):
            print(h, k, "of", z, data[(z, h, k)], "pooled", data[(z, "", k)])
        print(options(s, p, tests)[choices(z, h, data)["combined"]])


def main() -> None:
    """Freeze the decisions before ratings and compare future regenerations."""
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--collect", action="store_true")
    group.add_argument("--score", action="store_true")
    parser.add_argument("sentences", nargs="*")
    args = parser.parse_args()
    if args.sentences:
        demonstrate(args.sentences)
        return
    filename = WORK / "full-slots.tsv"
    if args.score or args.collect:
        with filename.open(encoding="utf-8", newline="") as source:
            items = list(csv.DictReader(source, delimiter="\t"))
        if args.collect:
            collect(items, "slots")
        report(items, "slots")
    else:
        items = draw()
        with filename.open("w", encoding="utf-8", newline="") as out:
            writer = csv.DictWriter(
                out, fieldnames=list(items[0]), delimiter="\t", lineterminator="\n"
            )
            writer.writeheader()
            writer.writerows(items)
        print("Decisions", Counter((r["role"], r["combined"]) for r in items))
        display(items, "slots")


if __name__ == "__main__":
    main()
