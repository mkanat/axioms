"""Recount all published scores by intersections of sets of original questions."""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.inquiries.checks.ledger import (
    items,
    methods,
    repeated,
    replies,
    verify_table,
)
from ai.training.inquiries.checks.source import ROOT, fold

if TYPE_CHECKING:
    from collections.abc import Iterable

    from ai.training.inquiries.checks.ledger import Item
    from ai.training.inquiries.checks.source import Words


type Marks = dict[str, int]
type Rows = dict[tuple[str, ...], Marks]
METRICS = (
    "answerability",
    "silent_unavailable",
    "through",
    "exact",
    "folded",
    "first",
    "folded_through",
)


class Panel(NamedTuple):
    """A group of questions, broken out by article."""

    total: int
    articles: dict[str, int]


class Result(NamedTuple):
    """Positive sets for each criterion and exact word counts."""

    words: list[Words]
    prefix: list[int]
    where: Marks


def bits(values: Iterable[bool]) -> int:
    """Assign one bit to each question number, preserving zeroes."""
    out = bytearray()
    for i, yes in enumerate(values):
        if i % 8 == 0:
            out.append(0)
        if yes:
            out[-1] |= 1 << (i % 8)
    return int.from_bytes(out, "little")


def members(mask: int) -> list[int]:
    """Unpack an arbitrary subset to recover the original indices."""
    return [i for i, c in enumerate(f"{mask:b}"[::-1]) if c == "1"]


def panels(observed: list[Item]) -> dict[str, Panel]:
    """Choose the earliest question and paragraph records by reverse overwrite."""
    first_q = {fold(r.q): i for i, r in reversed(list(enumerate(observed)))}
    first_p = {r.row: i for i, r in reversed(list(enumerate(observed)))}
    n = len(observed)
    all_mask = (1 << n) - 1
    available = bits(bool(r.a) for r in observed)
    aligned = bits(r.aligned for r in observed)
    question = set(first_q.values())
    paragraph = set(first_p.values())
    pages: Marks = defaultdict(int)
    for i, r in enumerate(observed):
        pages[str(r.article)] |= 1 << i
    masks = {
        "all": all_mask,
        "available": available,
        "unavailable": all_mask ^ available,
        "aligned": aligned,
        "partial": available & ~aligned,
        "first_passage": bits(i in paragraph for i in range(n)),
        "first_question": bits(i in question for i in range(n)),
    }
    return {
        key: Panel(b, {k: m & b for k, m in pages.items() if m & b})
        for key, b in masks.items()
        if b
    }


def contained(p: Words, w: Words) -> bool:
    """Compare lossless delimited strings with both edges fixed."""
    if not w:
        return False
    return (" " + " ".join(w) + " ") in (" " + " ".join(p) + " ")


def common(w: Words, accepted: frozenset[Words]) -> int:
    """Take the greatest attainable length across all allowed answers."""
    n = 0
    for a in accepted:
        if a[:n] != w[:n]:
            continue
        while n < len(a) and n < len(w) and a[n] == w[n]:
            n += 1
    return n


def score(data: list[Item], pred: list[Words]) -> Result:
    """Build a separate set for each event. Abstention itself has no words."""
    n = (1 << len(data)) - 1
    zipped = list(zip(data, pred, strict=True))
    lengths = [{len(x) for x in row.a} for row in data]
    prefix = [common(w, row.a) for row, w in zipped]
    written = bits(map(bool, pred))
    known = bits(bool(row.a) for row in data)
    unknown = n ^ known
    abstained = n ^ written
    right = bits(w in row.a for row, w in zipped)
    insensitive = bits(fold(w) in row.f for row, w in zipped)
    silent = abstained & unknown
    return Result(
        pred,
        prefix,
        {
            "n": n,
            "available": known,
            "unavailable": unknown,
            "issued": written,
            "answered_available": known & written,
            "answered_unavailable": unknown & written,
            "missed_available": known & abstained,
            "silent_unavailable": silent,
            "answerability": (written & known) | silent,
            "in_passage": bits(contained(row.p, w) for row, w in zipped),
            "in_question": bits(contained(row.q, w) for row, w in zipped),
            "first": bits(map(bool, prefix)),
            "first_two": bits(k >= 2 for k in prefix),
            "first_three": bits(k >= 3 for k in prefix),
            "multi_possible": bits(max(x, default=0) >= 2 for x in lengths),
            "three_possible": bits(max(x, default=0) >= 3 for x in lengths),
            "right_length": bits(
                len(w) in x for x, w in zip(lengths, pred, strict=True)
            ),
            "too_short_prefix": bits(
                any(a[: len(w)] == w for a in row.a) for row, w in zipped
            )
            & written
            & ~right,
            "too_long_prefix": bits(
                any(w[:k] in row.a for k in range(1, len(w))) for row, w in zipped
            )
            & ~right,
            "plausible": bits(w in row.rejected for row, w in zipped),
            "exact": right,
            "folded": insensitive,
            "through": right | silent,
            "folded_through": insensitive | silent,
        },
    )


def counts(table: Marks, mask: int) -> Marks:
    """Count a set intersection for every named measurement."""
    return {k: (mask & a).bit_count() for k, a in table.items()}


def totals(res: Result, mask: int) -> Marks:
    """Keep lengths separate from individual binary outcomes."""
    v = counts(res.where, mask)
    choose = members(mask)
    v["words"] = sum(len(res.words[i]) for i in choose)
    v["through_prefix"] = sum(res.prefix[i] for i in choose)
    return v


def effects(a: Result, b: Result) -> Marks:
    """Take either set difference to get gains and losses."""
    x, y = a.where, b.where
    pool = list(zip(a.words, b.words, strict=True))
    lengths = list(zip(a.prefix, b.prefix, strict=True))
    altered = bits(u != v for u, v in pool)
    both = x["issued"] & y["issued"]
    out = {
        "n": x["n"],
        "changed": altered,
        "both_issued": both,
        "changed_both_issued": both & altered,
        "more_prefix": bits(i > j for i, j in lengths),
        "less_prefix": bits(i < j for i, j in lengths),
        "longer": bits(len(u) > len(v) for u, v in pool),
        "shorter": bits(len(u) < len(v) for u, v in pool),
    }
    for k in METRICS:
        out["win_" + k] = x[k] & ~y[k]
        out["lose_" + k] = y[k] & ~x[k]
    return out


def compare(a: Result, b: Result, domain: Panel) -> tuple[Marks, dict[str, Marks]]:
    """Calculate each sign directly from two article totals."""
    changes = effects(a, b)
    report = counts(changes, domain.total)
    local = {article: counts(changes, p) for article, p in domain.articles.items()}
    report["articles"] = len(local)
    for key in METRICS:
        shift = [
            (v & a.where[key]).bit_count() - (v & b.where[key]).bit_count()
            for v in domain.articles.values()
        ]
        report["up_" + key] = sum(s > 0 for s in shift)
        report["down_" + key] = sum(s < 0 for s in shift)
        report["max_" + key] = max(shift)
        report["min_" + key] = min(shift)
    return report, local


def read_table(path: Path, labels: tuple[str, ...]) -> Rows:
    """Use full key tuples and require one row per key."""
    table = {}
    with path.open(encoding="utf-8") as f:
        rows = csv.reader(f, delimiter="\t")
        fields = next(rows)
        if tuple(fields[: len(labels)]) != labels or len(set(fields)) != len(fields):
            raise ValueError(path)
        for row in rows:
            k = tuple(row[: len(labels)])
            if k in table:
                raise ValueError((path, k))
            table[k] = {
                field: int(s)
                for field, s in zip(fields[len(k) :], row[len(k) :], strict=True)
            }
    return table


def agree(name: str, computed: Rows, expected: Rows) -> int:
    """Report a disagreement even if positive and negative discrepancies cancel."""
    if computed.keys() != expected.keys():
        raise ValueError(
            (name, "Different rows", list(computed.keys() ^ expected.keys())[:5])
        )
    for k, values in computed.items():
        if values != expected[k]:
            raise ValueError((name, k, values.items() ^ expected[k].items()))
    return sum(map(len, computed.values()))


def audit(folder: Path, split: str, base: Path = ROOT) -> Marks:
    """Reconstruct all three score tables from the same sealed questions."""
    ledgers = methods(folder, split, base)
    verify_table(folder, split, base)
    records = items(split, base)
    domains = panels(records)
    same = repeated(records)
    expected = read_table(folder / "outcomes.tsv", ("group", "method"))
    contrast = read_table(folder / "pairs.tsv", ("group", "method", "baseline"))
    articles = read_table(
        folder / "articles.tsv", ("group", "method", "baseline", "article")
    )
    scores = {
        m: score(records, replies(p, len(records), same)) for m, p in ledgers.items()
    }
    measures: Rows = {
        (k, m): totals(r, d.total)
        for k, d in domains.items()
        for m, r in scores.items()
    }
    overall: Rows = {}
    local: Rows = {}
    choices = {(x, y) for _, x, y in contrast}
    for x, y in sorted(choices):
        if x == y:
            raise ValueError("Self comparison")
        for k, d in domains.items():
            outcome, by_page = compare(scores[x], scores[y], d)
            overall[(k, x, y)] = outcome
            for article, record in by_page.items():
                local[(k, x, y, article)] = record
    return {
        "questions": len(records),
        "groups": len(domains),
        "articles": len(domains["all"].articles),
        "writers": len(scores),
        "contrasts": len(choices),
        "duplicate_requests": len(same),
        "outcome_cells": agree("outcomes", measures, expected),
        "pair_cells": agree("pairs", overall, contrast),
        "article_cells": agree("articles", local, articles),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "reserve", "final"))
    parser.add_argument("folder", type=Path, nargs="+")
    args = parser.parse_args()
    for folder in args.folder:
        print(folder, audit(folder, args.split), flush=True)
