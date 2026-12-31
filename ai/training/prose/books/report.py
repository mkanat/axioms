"""Pair each opening with itself, then measure concentration across books."""

from __future__ import annotations

import argparse
import csv
import math
import statistics
from itertools import chain
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.overlap import excluded
from ai.training.corpus.pg19 import DEST
from ai.training.prose.books.audit import audit
from ai.training.prose.books.prepare import BASE, inventory
from ai.training.prose.books.run import work
from ai.training.prose.returns.report import read
from ai.training.prose.run import compile_program

if TYPE_CHECKING:
    from collections.abc import Iterable

HERE = Path(__file__).parent
type Key = tuple[str, str, str, str]
type Row = dict[str, str | int]
MAIN = ("group", "metric", "base", "trial")
ORIGINS = ("group", "source", "width", "evidence")


class Counts(NamedTuple):
    """Hits and paired changes in one book."""

    n: int
    before: int
    after: int
    changed: int
    win: int
    loss: int

    @property
    def net(self) -> int:
        """Additional exact answers."""
        return self.after - self.before

    @property
    def pp(self) -> float:
        """Difference in percentage points."""
        return 100 * self.net / self.n


type Books = dict[int, Counts]
type Ledger = dict[Key, Books]


def total(books: Books) -> Counts:
    """Compute the opening-weighted counts without averaging any rates."""
    return Counts(*(sum(x) for x in zip(*books.values(), strict=True)))


def load(path: Path, columns: Key = MAIN) -> Ledger:
    """Check every paired count and reject repeated book records."""
    ledger: Ledger = {}
    with path.open(encoding="ascii", newline="") as file:
        for r in csv.DictReader(file, delimiter="\t"):
            key = r[columns[0]], r[columns[1]], r[columns[2]], r[columns[3]]
            book = int(r["book"])
            d = Counts(*(int(r[k]) for k in Counts._fields))
            if not (d.net == d.win - d.loss and d.win + d.loss <= d.changed <= d.n):
                raise ValueError(f"Invalid comparison {key}")
            if book in ledger.setdefault(key, {}):
                raise ValueError(f"Repeated book in {key}")
            ledger[key][book] = d
    return ledger


def names(key: Key, columns: Key = MAIN) -> Row:
    """Use the same column names as the raw counts."""
    return dict(zip(columns, key, strict=True))


def pp(value: float) -> str:
    """Keep six decimal places for small differences."""
    return f"{value:.6f}"


def summary(key: Key, books: Books, longest: int, columns: Key = MAIN) -> Row:
    """Weight books equally and recompute the pooled change after deletions."""
    d = total(books)
    n = len(books)
    rates = [x.pp for x in books.values()]
    loo = [100 * (d.net - x.net) / (d.n - x.n) for x in books.values() if x.n < d.n]
    removed = books.get(longest, Counts(0, 0, 0, 0, 0, 0))
    gains = [i for i in books if books[i].net > 0]
    gains.sort(key=lambda i: (-books[i].net, i))
    top = gains[:3]
    return {
        **names(key, columns),
        **d._asdict(),
        "net": d.net,
        "pp": pp(d.pp),
        "books": n,
        "up": len(gains),
        "down": sum(x.net < 0 for x in books.values()),
        "mean_pp": pp(statistics.fmean(rates)),
        "se_pp": pp(statistics.stdev(rates) / math.sqrt(n)) if n > 1 else "",
        "loo_min_pp": pp(min(loo)) if loo else "",
        "loo_max_pp": pp(max(loo)) if loo else "",
        "n_without_longest": d.n - removed.n,
        "net_without_longest": d.net - removed.net,
        "n_without_top3": d.n - sum(books[i].n for i in top),
        "net_without_top3": d.net - sum(books[i].net for i in top),
    }


def check(base: Path, split: str, ledger: Ledger) -> None:
    """Cross-check return decisions with the common independent prose scorer."""
    binary = compile_program("score", base)
    for literal, method, label in (
        ("one", "return", "primary"),
        ("one_col", "return_col", "columns"),
    ):
        path = base / "prose" / "returns" / f"{split}.{label}"
        for r in read([binary, base, split, literal, "file", path]):
            group = r["group"]
            for metric, suffix in (
                ("first", "1"),
                ("two", "2"),
                ("three", "3"),
                ("six", "6"),
                ("full", "_full"),
            ):
                key = (group, metric, literal, method)
                if key not in ledger:
                    if group == "all":
                        raise ValueError(f"Missing main comparison {key}")
                    continue
                d = total(ledger[key])
                n = r["n"] if metric in {"first", "full"} else r["n" + suffix]
                if (d.n, d.before, d.after) != (
                    int(n),
                    int(r["base" + suffix]),
                    int(r["trial" + suffix]),
                ):
                    raise ValueError(f"Different opportunity or hit counts {key}")
                if metric in {"first", "six"} and d[3:] != tuple(
                    int(r[k + suffix]) for k in ("diff", "win", "lose")
                ):
                    raise ValueError(f"Different paired changes {key}")


def proposals(path: Path, ledger: Ledger) -> list[Row]:
    """Count written sixes even if the author stopped earlier."""
    by_method: dict[str, dict[str, int | str]] = {}
    with path.open(encoding="ascii", newline="") as file:
        for r in csv.DictReader(file, delimiter="\t"):
            del r["book"]
            method = r.pop("method")
            group = by_method.setdefault(method, {})
            for k, v in r.items():
                group[k] = int(group.get(k, 0)) + int(v) if v else ""
    for (g, m, left, right), books in ledger.items():
        if g == "all" and m == "six":
            d = total(books)
            if d.before != by_method[left]["hit"] or d.after != by_method[right]["hit"]:
                raise ValueError("Generated and reference hits differ")
        if g in {"new", "unseen"} and m == "six":
            for method, k in [(left, "before"), (right, "after")]:
                value = by_method[method][g + "_hit"]
                if value != "" and value != getattr(total(books), k):
                    raise ValueError("Inconsistent novel sixes")
    return [{"method": method, **r} for method, r in by_method.items()]


def origins(path: Path, ledger: Ledger, longest: int) -> list[Row]:
    """Check support and unknown spelling partitions for every book."""
    table = load(path, ORIGINS)
    joint = next(
        books
        for (g, m, b, t), books in ledger.items()
        if g == "all"
        and m == "first"
        and b in {"one_col", "three_col"}
        and t == "joint_col"
    )
    for i, full in joint.items():
        counts: dict[str, list[Counts]] = {}
        for (g, _, _, _), books in table.items():
            if i in books:
                counts.setdefault(g, []).append(books[i])
        active = counts.get("support", [])
        if (
            sum(c.changed for c in active),
            sum(c.win for c in active),
            sum(c.loss for c in active),
        ) != full[3:]:
            raise ValueError("Incomplete support tally")
        if sum(c.n for c in counts.get("joint_target", [])) != sum(
            c.n for c in counts.get("return_target", [])
        ):
            raise ValueError("Missing unseen spellings")
        for method in ("joint", "return"):
            if sum(c.after for c in counts.get(method + "_target", [])) != sum(
                c.after for c in counts.get(method + "_offer", [])
            ):
                raise ValueError("Wrong unknown-word hits")
    return [summary(k, books, longest, ORIGINS) for k, books in table.items()]


def by_book(ledger: Ledger, ids: list[str]) -> Iterable[Row]:
    """Retain the primary endpoints per document for independent reweighting."""
    for key, books in ledger.items():
        group, metric, baseline, trial = key
        if group != "all" or metric not in {"first", "six"}:
            continue
        if baseline not in {"one", "one_col", "three", "three_col"} or trial not in {
            "one_col",
            "three",
            "three_col",
            "return",
            "return_col",
            "joint",
            "joint_col",
        }:
            continue
        for i, d in books.items():
            yield {"id": ids[i], **names(key), **d._asdict()}


def save(path: Path, rows: list[Row]) -> None:
    """Save compact, inspectable tab-separated tables."""
    with path.open("w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(
            output, fieldnames=list(rows[0]), delimiter="\t", lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(rows)


def examples(base: Path, split: str, ids: list[str]) -> list[Row]:
    """Decode just the short selections, keeping the original paragraph coordinates."""
    fields = ("prefix", "before", "after", "actual")
    with (work(base) / f"{split}.examples.tsv").open(
        encoding="ascii", newline=""
    ) as file:
        rows = list(csv.DictReader(file, delimiter="\t"))
    needed = {int(w) for r in rows for k in fields for w in r[k].split()}
    words = {0: "[End]", 2**32 - 1: "[abstain]"}
    with (
        (base / "links" / "index" / "words").open(encoding="utf-8") as training,
        (base / "prose" / split / "new").open(encoding="utf-8") as new,
    ):
        for i, word in enumerate(chain(training, new)):
            if i and i in needed:
                words[i] = word.rstrip("\n")
    result: list[Row] = []
    for r in rows:
        r["book"] = ids[int(r["book"])]
        for k in fields:
            r[k] = " ".join(words[int(w)] for w in r[k].split())
        result.append(dict(r))
    return result


def archive(base: Path, split: str, ids: list[str], out: Path) -> None:
    """Validate all denominators before publishing the small tables."""
    folder = work(base)
    print("Audit", audit(base, split), flush=True)
    ledger = load(folder / f"{split}.paired.tsv")
    check(base, split, ledger)
    generated = proposals(folder / f"{split}.proposals.tsv", ledger)
    primary = ledger[("all", "first", "one", "return")]
    if set(primary) != set(range(len(ids))):
        raise ValueError("Wrong book grouping")
    longest = max(primary, key=lambda i: primary[i].n)
    sources = origins(folder / f"{split}.origins.tsv", ledger, longest)
    print("Longest", ids[longest], primary[longest].n, "of", total(primary).n)
    save(
        out / f"{split}.tsv",
        [summary(k, books, longest) for k, books in ledger.items()],
    )
    save(out / f"{split}.proposals.tsv", generated)
    save(out / f"{split}.origins.tsv", sources)
    if selected := examples(base, split, ids):
        save(out / f"{split}.examples.tsv", selected)
    save(out / f"{split}.books.tsv", list(by_book(ledger, ids)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    s = parser.parse_args().split
    archive(BASE, s, [b.name for b in inventory(DEST, s, excluded(s))], HERE)
