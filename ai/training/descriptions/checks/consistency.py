"""Cross-check published counts using only arithmetic on the count sheets."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

type Row = dict[str, int]
type Table = dict[str, Row]
type Book = dict[str, Table]


def tables(path: Path) -> Book:
    """Read integer counts by table, panel and column name."""
    book: Book = {}
    with path.open(encoding="utf-8") as f:
        reader = csv.reader(f, delimiter="\t")
        if next(reader) != ["table", "row", "column", "value"]:
            raise ValueError("Unknown column layout")
        for title, name, k, n in reader:
            row = book.setdefault(title, {}).setdefault(name, {})
            if k == "equally_weighted":
                if not 0 <= float(n) <= 1:
                    raise ValueError((title, name, k, n))
                continue
            if k in row or not n.isdecimal():
                raise ValueError((title, name, k, n))
            row[k] = int(n)
    return book


def equal(context: str, *values: int) -> None:
    """Fail with the relevant comparison if two derived totals differ."""
    if len(set(values)) != 1:
        raise ValueError((context, values))


def partition(t: Table, total: str, groups: str, fields: str) -> None:
    """Count questions across disjoint conditions, leaving out page signs."""
    for k in fields.split():
        equal(f"{groups} by {k}", t[total][k], sum(t[g][k] for g in groups.split()))


def openings(book: Book) -> None:
    """Recover the same denominator via several independent classifications."""
    blank = book["Changing the short row"]
    prefix = book["Supplied openings"]
    keys = "n raw exact win loss"
    for groups in (
        "clear same_32 same_paragraph",
        "unseen_label once 2_to_9 10_to_99 hundred_up",
        "contiguous in_order reordered reused new_mass",
    ):
        partition(blank, "paired", groups, keys)
    partition(
        blank, "new", "two_pieces three_or_more_pieces impossible_from_pieces", keys
    )
    for groups in ("terminal nonterminal", "cut_1 cut_2 cut_3_up"):
        partition(prefix, "paired", groups, keys + " first")
    for t in (blank, prefix):
        for g, r in t.items():
            equal(g, r["exact"] + r["loss"], r["raw"] + r["win"])
    start = book["From Start"]["selected"]
    equal("whole matches", start["exact"], blank["paired"]["exact"])
    equal("forms", start["forms"], blank["first_form"]["n"])
    equal(
        "pages",
        start["n"],
        prefix["cut_1"]["n"],
        prefix["terminal"]["n"],
        prefix["paired"]["pages"],
    )
    equal("immediate End", prefix["terminal"]["first"], prefix["terminal"]["exact"])
    # Each label of length L gives one Start and L positive openings. Counting
    # the real words left at each cut yields the same totals at a shifted cut.
    distance = book["How far can the writer continue?"]
    equal("two or more tokens", distance["blank selected"]["n2"], prefix["cut_2"]["n"])
    equal(
        "at least one real word remains",
        distance["prefix selected"]["n"],
        prefix["nonterminal"]["n"],
    )


def intervals(book: Book) -> None:
    """Link whole decision counts to new sequences, word removal and re-reading."""
    tickets = (
        ("blank", "Changing the short row", "paired", "new", "Novel whole answers"),
        (
            "prefix",
            "Supplied openings",
            "nonterminal",
            "new_both_two_up",
            "Novel continuations",
        ),
    )
    alpha = book["Removing dates and punctuation"]
    rolls = book["Intervals between requests"]
    for kind, panel, full, group, novel in tickets:
        t = book[panel]
        new = book[novel]["selected"]
        view = alpha[kind + " new"]
        # A new suffix implies a new whole. Any occurrence of the whole would
        # otherwise witness that very suffix.
        equal(kind, t[group]["n"], view["targets"], new["eligible_new"])
        equal(kind, t[group]["exact"], view["exact"], new["exact_new"])
        equal(kind, view["proposed"], new["proposed_new"])
        a = alpha[kind + " with_digit"]
        b = alpha[kind + " without_digit"]
        for k in ("targets", "proposed", "exact", "same_words"):
            equal(kind + " " + k, view[k], a[k] + b[k])
        for label, expected in zip(
            (("blank", "new") if kind == "blank" else ("supplied", "unseen_two_up")),
            (t[full], t[group]),
            strict=True,
        ):
            for width in (1, 2, 3, 6):
                name = f"{label} {width}"
                r = rolls[name]
                equal(name, r["n"], expected["n"])
                equal(name, r["direct"], expected["exact"])
                equal(name, r["direct"] + r["gains"], r["exact"] + r["losses"])
    for name, r in book["Retrospective bound"].items():
        equal(
            name,
            r["possible"],
            r["direct"] + r["one_revision"] + r["several_necessary"],
        )
        if name.startswith("selected "):
            roll = rolls[name.split()[1] + " 1"]
            equal(name, r["iterated"], roll["exact"])
            equal(name, r["direct"], roll["direct"])


def moves(book: Book) -> None:
    """Check agreement across separately reported joint and marginal counts."""
    positions = book["Competing spellings"]
    for name, r in book["Paired competition"].items():
        a, b = name.split("-")
        equal(name, positions[a]["at"], r["a"], r["both"] + r["only_a"])
        equal(name, positions[b]["at"], r["b"], r["both"] + r["only_b"])
    t = book["Changing the occupied position"]
    s = book["Replacing or swapping one word"]["selected"]
    for k in ("one", "two"):
        equal(k, t["author " + k]["placed"], s[k + "_at"])
    equal("swap", t["author swap"]["exact"], s["swap_exact"])
    for name, r in book["Do the two changes compose?"].items():
        group = name.split()[0]
        both = book["Two separated words"]["selected " + group]
        equal(name, r["n"], both["n"])
        for k in ("at", "exact"):
            if both["four_" + k] > r["joint_" + k] or r["both_" + k] > min(
                r["singles_" + k], r["joint_" + k]
            ):
                raise ValueError((name, k))


def check(path: Path) -> None:
    """Validate a complete publication without opening the data it came from."""
    book = tables(path)
    openings(book)
    intervals(book)
    moves(book)
    print(path, "partitions, changes and paired counts agree")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    args = parser.parse_args()
    check(Path(__file__).parent / "counts" / f"{args.split}.tsv")
