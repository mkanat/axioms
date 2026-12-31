"""Cross-check ledgers, grouped differences and the two independent readings of long replies."""

from __future__ import annotations

import csv
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.expand import cards, ledger

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

type Counts = dict[str, int]
type Table = dict[tuple[str, str, str], Counts]
DIRECTIONS = (
    ("next", "up1", "down1"),
    ("six", "up6", "down6"),
    ("through", "up", "down"),
    ("complete", "gain_end", "loss_end"),
    ("segment", "gain_seg", "loss_seg"),
)


class Totals(NamedTuple):
    """Track every issued request and every missing label separately."""

    issued: int
    scored: int
    swapped: int
    paired: int
    exchanged: int


def rows(path: Path) -> Iterator[dict[str, str]]:
    """Require complete rows, including every comparison field."""
    with path.open(encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            if not all(row) or not all(row.values()):
                raise ValueError("Missing table field")
            yield row


def table(path: Path) -> Table:
    """Recover the raw comparison totals with a single copy of each key."""
    out: Table = {}
    for row in rows(path):
        key = row.pop("group"), row.pop("method"), row.pop("versus")
        if key in out:
            raise ValueError((path, key, "Repeated key"))
        out[key] = {k: int(v) for k, v in row.items()}
    return out


def paired(stats: Table) -> None:
    """Every direction of comparison must give the same totals for a given rule."""
    sizes: dict[str, tuple[int, ...]] = {}
    outcomes: dict[tuple[str, str, str], int] = {}
    for (group, name, basis), v in stats.items():
        size = tuple(v[k] for k in ("n", "n2", "n3", "n6"))
        if (
            sizes.setdefault(group, size) != size
            or tuple(sorted(size, reverse=True)) != size
        ):
            raise ValueError((group, "Different denominators"))
        if not (
            v["six"] <= v["three"] <= v["two"] <= v["next"] <= v["answered"] <= v["n"]
            and v["complete"] <= v["ended"] <= v["answered"]
            and v["through"] == v["six"] + v["complete"]
            and v["six"] <= v["n6"]
            and v["two"] <= v["n2"]
            and v["three"] <= v["n3"]
            and all(k >= 0 for k in v.values())
        ):
            raise ValueError((group, name, "Inconsistent counts"))
        for field, gained, lost in DIRECTIONS:
            value = v[field]
            original = value - v[gained] + v[lost]
            if (
                v[gained] > value
                or v[gained] + v[lost] > v["differs"]
                or original > v["n"]
            ):
                raise ValueError((group, name, basis, "Unpaired changes"))
            for method, result in ((name, value), (basis, original)):
                # One wrong-description comparison per method. Its alternative
                # does not have a shared method name across writers.
                if method == "other_description":
                    continue
                key = group, method, field
                if outcomes.setdefault(key, result) != result:
                    raise ValueError((key, "Directional counts disagree"))


def placements(stats: Table) -> int:
    """Check both nested partitions of transferred votes, including all directions."""
    by_group = {
        g: r for (g, m, b), r in stats.items() if (m, b) == ("reciprocal", "aligned")
    }
    groups = ("placed_one", "placed_different", "placed_some", "placed_unanimous")
    for total, parts in (
        ("placed", groups),
        ("varied", tuple(g + "_varied" for g in groups)),
        *((g, (g + "_varied", g + "_no_other")) for g in groups),
    ):
        for key in by_group["all"]:
            actual = by_group.get(total, {}).get(key, 0)
            total_parts = sum(by_group.get(g, {}).get(key, 0) for g in parts)
            if actual != total_parts:
                raise ValueError((total, key, "Incomplete placement groups"))
    return by_group.get("placed", {}).get("n", 0)


def longer(folder: Path) -> None:
    """Check the common first ballot of each longer writer, including the reverse votes."""
    totals = table(folder / "long.tsv")
    decisions = table(folder / "decisions.tsv")
    paired(decisions)
    count: dict[str, int] = {}
    for (group, method, base), v in totals.items():
        if count.setdefault(group, v["n"]) != v["n"]:
            raise ValueError("Unequal long reply samples")
        if method.endswith("_again"):
            earlier = method.removesuffix("_again") + "_once"
            original = totals[(group, earlier, "plain_once")]
            if v["exact6"] != original["exact6"]:
                raise ValueError((group, earlier, "First six changed"))
            if base == earlier:
                for field, width in (("exact12", "12"), ("through36", "36")):
                    if (
                        v[field] - v["up" + width] + v["down" + width]
                        != original[field]
                    ):
                        raise ValueError("Long paired differences disagree")
    for (group, method, baseline), v in decisions.items():
        sample, basis = group.split("_")
        if v["n"] != count[sample]:
            raise ValueError("Reverse reading omitted a case")
        expected = {"base": basis, "always": "reciprocal"}.get(method)
        if expected and baseline == "base":
            initial = totals[(sample, expected + "_once", "plain_once")]
            if v["six"] != initial["exact6"] or v["n6"] != initial["n6"]:
                raise ValueError("Direct and reverse passes disagree")
    recoveries(folder, count)


def recoveries(folder: Path, count: dict[str, int]) -> None:
    """Check every writer was given the same unchanged opening as a control."""
    same: dict[tuple[str, str], int] = {}
    for r in rows(folder / "recovery.tsv"):
        group = r["group"]
        if int(r["n"]) != count[group]:
            raise ValueError("Missing return proposals")
        key = group, r["short"]
        original = int(r["recovered"]) - int(r["gain"]) + int(r["loss"])
        if same.setdefault(key, original) != original:
            raise ValueError("Recovered opening baseline disagrees")


def check(root: Path, k: int) -> Totals:
    """Reconcile a cut's response and control counts independently of its scorer."""
    folder = root / str(k)
    main = table(folder / "effects.tsv")
    paired(main)
    given = cards.keys(folder)
    issued = len(given)
    swaps = sum(j != -1 for _, j in given)
    comparisons = main[("swapped", "plain", "other_description")]
    valid = main[("all", "plain", "plain")]["n"]
    if (k and (valid != issued or comparisons["n"] != swaps)) or valid > issued:
        raise ValueError("Missing answer records")
    if (
        swaps % 2
        or comparisons["n"] % 2
        or comparisons["n"] > swaps
        or comparisons["differs"]
    ):
        raise ValueError("A swap changed the opening-only reply")
    width = ledger.OBS.size + len(ledger.METHODS) * ledger.RESULT.size
    sizes = {"primary": issued, "swap": swaps}
    if k == 8:
        sizes["masked"] = issued
    for name, n in sizes.items():
        if (folder / (name + ".ledger")).stat().st_size != n * width:
            raise ValueError((name, "Wrong ledger length"))
    if k:
        longer(folder)
    return Totals(issued, valid, swaps, comparisons["n"], placements(main))


def report(root: Path, dest: Path) -> None:
    """Publish request and swap denominators alongside the comparison tables."""
    with dest.open("w", encoding="ascii", newline="") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(("cut", *Totals._fields))
        for k in (0, 2, 8):
            writer.writerow((k, *check(root, k)))
