"""Blindly compare the form and proposition of three alternative wordings."""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from itertools import product
from typing import TYPE_CHECKING

from ai.training.questions.panel import BATCH, HERE, WORK, fingerprint, priority

if TYPE_CHECKING:
    from collections.abc import Iterator

type Row = dict[str, str]
OPTIONS = ("base", "swap", "origin")
READERS = ("a", "b")


def sample() -> list[Row]:
    """Select by ID before reading any ratings or written references."""
    grouped: dict[tuple[str, str], list[Row]] = defaultdict(list)
    with (WORK / "full-family.tsv").open(encoding="utf-8", newline="") as file:
        for r in csv.DictReader(file, delimiter="\t"):
            if len({r[name] for name in OPTIONS}) != 3:
                continue
            role = "main" if r["base"] != r["oriented"] else "opposite"
            r["role"] = role
            grouped[(r["direction"], role)].append(r)
    selected = []
    for direction, role in product(("ask", "tell"), ("main", "opposite")):
        n = 120 if role == "main" else 40
        source = grouped[(direction, role)]
        print(direction, role, "distinct triples", len(source), "draw", n)
        if len(source) < n:
            raise ValueError("Insufficient distinct outputs")
        selected.extend(sorted(source, key=lambda r: priority("sense/" + r["uid"]))[:n])
    return selected


def batches(items: list[Row], reader: str) -> Iterator[tuple[int, list[Row]]]:
    """Give raters different orders and local ID values."""
    ranked = sorted(items, key=lambda r: priority("review/" + reader + "/" + r["uid"]))
    for i in range(0, len(items), BATCH):
        yield i // BATCH, ranked[i : i + BATCH]


def code(r: Row, reader: str) -> str:
    """Supply an opaque local ID."""
    return priority("code/" + reader + "/" + r["uid"]).hex()[:9]


def order(r: Row, reader: str) -> list[str]:
    """Rank the proposals independently for each row and reader."""
    return sorted(
        OPTIONS, key=lambda name: priority(f"order/{reader}/{r['uid']}/{name}")
    )


def display(items: list[Row], name: str = "sense") -> None:
    """Show only a local ID, source and three output sequences."""
    for reader in READERS:
        for i, batch in batches(items, reader):
            with (WORK / f"{name}-{reader}{i}.tsv").open("w", encoding="utf-8") as out:
                for r in batch:
                    line = [
                        code(r, reader),
                        r["source"].casefold(),
                        *(r[k] for k in order(r, reader)),
                    ]
                    out.write("\t".join(line) + "\n")


def identity(r: Row) -> list[str]:
    """Bind the ratings to the exact choices presented."""
    return [r["uid"], fingerprint(tuple(r[k] for k in ("source", *OPTIONS)))]


def collect(items: list[Row], name: str = "sense") -> None:
    """Disclose the presentation order only after all ratings are finished."""
    for reader in READERS:
        for i, batch in batches(items, reader):
            file = WORK / f"{name}-{reader}{i}-ratings.tsv"
            for line, r in zip(
                file.read_text(encoding="utf-8").splitlines(), batch, strict=True
            ):
                uid, ratings = line.split("\t")
                if uid != code(r, reader):
                    raise ValueError(f"Wrong ID in {file}")
                given = dict(zip(order(r, reader), ratings, strict=True))
                r[reader] = "".join(given[k] for k in OPTIONS)
    with (HERE / f"{name}.tsv").open("w", encoding="utf-8", newline="") as file:
        out = csv.writer(file, delimiter="\t", lineterminator="\n")
        out.writerow(("uid", "digest", *READERS))
        for r in items:
            out.writerow([*identity(r), *(r[k] for k in READERS)])


def report(items: list[Row], name: str = "sense") -> None:
    """Compare methods and distinguish English form from preserving a proposition."""
    with (HERE / f"{name}.tsv").open(encoding="utf-8", newline="") as file:
        for r, ref in zip(items, csv.DictReader(file, delimiter="\t"), strict=True):
            if identity(r) != [ref["uid"], ref["digest"]]:
                raise ValueError("Unrecognized proposal or ID")
            for reader in READERS:
                ratings = ref[reader]
                if len(ratings) != 3 or set(ratings) - set("012"):
                    raise ValueError("Unrecognized code")
                r[reader] = ratings
    fields = [
        "direction",
        "role",
        "method",
        "total",
        "same",
        "form_a",
        "form_b",
        "both_form",
        "accept_a",
        "accept_b",
        "both_accept",
        "base_only",
        "other_only",
    ]
    categories = sorted({(r["direction"], r["role"]) for r in items})
    rules = (
        (*OPTIONS, "oriented", "signed", "lexical", "other_endings")
        if name == "sense"
        else OPTIONS
    )
    with (HERE / f"{name}-scores.tsv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, delimiter="\t", lineterminator="\n")
        writer.writerow(fields)
        for direction, role in categories:
            rows = [
                r for r in items if r["role"] == role and r["direction"] == direction
            ]
            base = {r["uid"] for r in rows if r["a"][0] == r["b"][0] == "2"}
            for method in rules:
                grades = {}
                for r in rows:
                    col = [r[k] for k in OPTIONS].index(r[method])
                    grades[r["uid"]] = (r["a"][col], r["b"][col])
                both = {u for u, score in grades.items() if score == ("2", "2")}
                values = list(grades.values())
                writer.writerow(
                    [
                        direction,
                        role,
                        method,
                        len(rows),
                        sum(a == b for a, b in values),
                        sum(a != "0" for a, b in values),
                        sum(b != "0" for a, b in values),
                        sum("0" not in score for score in values),
                        sum(a == "2" for a, b in values),
                        sum(b == "2" for a, b in values),
                        len(both),
                        len(base - both),
                        len(both - base),
                    ]
                )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--collect", action="store_true")
    group.add_argument("--score", action="store_true")
    args = parser.parse_args()
    selected = sample()
    if args.collect:
        collect(selected)
    if args.collect or args.score:
        report(selected)
    else:
        display(selected)
