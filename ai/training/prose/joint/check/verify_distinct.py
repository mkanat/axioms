"""Check the two confirmation decisions against the separate paired counts."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.prose.joint.check.verify import lines, tables

if TYPE_CHECKING:
    from ai.training.prose.joint.check.verify import Panel, Row

PARTS = ("both", "cells_only", "nearest_only", "neither")
OVERLAP = ("all", "clear", "absent", "clear_absent", "letters")
PAIR = ("gain", "loss", "up", "down")


def screen(name: str) -> Panel:
    """Load one result per group and scope, preserving the two decisions."""
    data = lines(name, "_distinct")
    header = next(data)
    rows = {}
    for scope, kind, *values in data:
        key = scope, kind
        if key in rows or kind not in {*PARTS, "all"}:
            raise ValueError(f"Unexpected group {key}")
        rows[key] = dict(zip(header[2:], map(int, values), strict=True))
    return rows


def identity(r: Row, kind: str) -> None:
    """When the words differ, at most one matches the author."""
    if r["one"] + r["primary"] > r["n"]:
        raise ValueError("Two correct choices at a change")
    for m in ("cells", "nearest"):
        if kind != "all":
            use = kind in {m + "_only", "both"}
            if (
                r[m + "_kept"] != (r["n"] if use else 0)
                or r[m] != r["primary" if use else "one"]
                or r[m + "_gain"] != (r["primary"] if use else 0)
                or r[m + "_loss"] != (r["one"] if use else 0)
            ):
                raise ValueError(f"Inconsistent retained word for {m} in {kind}")
    if kind != "all":
        paired = {
            "cells_only": (r["primary"], r["one"]),
            "nearest_only": (r["one"], r["primary"]),
        }.get(kind, (0, 0))
        if paired != (r["cells_over_nearest_gain"], r["cells_over_nearest_loss"]):
            raise ValueError(f"Incorrect opposing words in {kind}")
    for label, left, right in (
        ("cells", "cells", "one"),
        ("nearest", "nearest", "one"),
        ("cells_over_nearest", "cells", "nearest"),
    ):
        gain, loss, up, down = (r[f"{label}_{k}"] for k in PAIR)
        if r["pages"] == r["n"] and (gain, loss) != (up, down):
            raise ValueError(f"Single-change signs differ for {label} in {kind}")
        if (
            gain - loss != r[left] - r[right]
            or gain + loss > r["n"]
            or up + down > r["pages"]
            or up > gain
            or down > loss
        ):
            raise ValueError(f"Inconsistent pairing for {label} in {kind}")


def parts(rows: Panel, scope: str) -> None:
    """Firsts are per group so only their article counts carry across rows."""
    for kind in ("all", *PARTS):
        first = rows.get(("first_" + scope, kind), {})
        full = rows.get((scope, kind), {})
        pages = full.get("pages")
        if first.get("n") != pages or first.get("pages") != pages:
            raise ValueError(f"Different article counts in {scope} for {kind}")
    for k, value in rows[(scope, "all")].items():
        if k != "pages" and not k.endswith(("_up", "_down")):
            total = sum(rows.get((scope, kind), {}).get(k, 0) for kind in PARTS)
            if total != value:
                raise ValueError(f"Incomplete partition of {scope} at {k}")


def shared(rows: Panel, details: Panel) -> None:
    """Check overlapping groups against the earlier corroboration report."""
    for prefix in ("", "first_"):
        for scope, source in (
            ("all", "all"),
            ("other_all", "other_pages"),
            ("clear", "clear"),
            ("absent", "both_absent"),
        ):
            r = rows[(prefix + scope, "all")]
            for m in ("cells", "nearest"):
                previous = details.get((prefix + source, m))
                if previous is None and m == "nearest" and scope in {"clear", "absent"}:
                    continue
                if previous is None:
                    raise ValueError("Missing corroboration group")
                keys = [(k, k) for k in ("n", "pages", "one", "primary")]
                keys.extend(((m, "trial"), (m + "_kept", "kept")))
                keys.extend((f"{m}_{k}", f"one_{k}") for k in PAIR)
                if m == "nearest":
                    keys.extend((f"cells_over_nearest_{k}", f"cells_{k}") for k in PAIR)
                for key, old in keys:
                    if r[key] != previous[old]:
                        raise ValueError(f"Mismatch at {prefix}{scope}, {key}")


def verify(name: str) -> None:
    """Check every article count, partition, and available shared measurement."""
    rows = screen(name)
    for (_, kind), record in rows.items():
        identity(record, kind)
    for scope in OVERLAP:
        parts(rows, scope)
        parts(rows, "other_" + scope)
    shared(rows, tables(name)[1])
    print(name, len(rows), "screen and agreement rows verified")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", choices=("dev", "test"))
    verify(parser.parse_args().dataset)
