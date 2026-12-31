"""Cross-check shared counts across the independently generated experiment reports."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.prose.joint.check.replay import CHOICES, HERE

if TYPE_CHECKING:
    from collections.abc import Iterator

type Row = dict[str, int]
type Panel = dict[tuple[str, str], Row]
ADDITIVE = (
    "n",
    "one",
    "primary",
    "raw",
    "kept",
    "trial",
    "one_gain",
    "one_loss",
    "primary_gain",
    "primary_loss",
    "cells_gain",
    "cells_loss",
)


def lines(name: str, part: str) -> Iterator[list[str]]:
    """Split a compact results table into fields."""
    data = (HERE / "results" / f"{name}{part}.txt").read_text(encoding="utf-8")
    for line in data.splitlines():
        yield line.split()


def tables(name: str) -> tuple[dict[str, Row], Panel]:
    """Validate withholding counts before returning the plain and conditional results."""
    data = lines(name, "_confirm")
    header = next(data)
    complete = {}
    details = {}
    for fields in data:
        if fields[0] == "scope":
            header = fields
        elif header[0] == "method":
            complete[fields[0]] = dict(
                zip(header[1:], map(int, fields[1:]), strict=True)
            )
        elif header[1] == "method":
            details[(fields[0], fields[1])] = dict(
                zip(header[2:], map(int, fields[2:]), strict=True)
            )
        else:
            r = details[(fields[0], "cells")]
            if tuple(map(int, fields[2:5])) != (
                r["n"],
                r["n"] - r["kept"],
                r["trial"] - r["primary"],
            ):
                raise ValueError("Matched comparison withheld the wrong subset")
    return complete, details


def sums(details: Panel, whole: str, parts: tuple[str, ...]) -> None:
    """Check every additive field over a specific partition, allowing empty groups."""
    total = details[(whole, "cells")]
    for field in ADDITIVE:
        if total[field] != sum(
            details.get((key, "cells"), {}).get(field, 0) for key in parts
        ):
            raise ValueError(f"Different {field} in {whole} from {parts}")


def panel(complete: dict[str, Row], details: Panel) -> None:
    """Require all of the expected support and selection partitions."""
    for parts in (
        ("sample", "other_changes"),
        ("cells_primary", "cells_one", "cells_other"),
        ("x_absent", "x_winner", "x_other"),
        ("xy_absent", "xy_confirmed", "xy_unknown"),
    ):
        sums(details, "all", parts)
    for pair in (
        ("extra_rows", "same_rows"),
        ("extra_positions", "same_positions"),
        ("same_site", "different_site"),
    ):
        sums(details, "cells_primary", pair)
    if (
        details[("sample", "cells")]["pages"]
        + details.get(("other_pages", "cells"), {}).get("pages", 0)
        != details[("all", "cells")]["pages"]
    ):
        raise ValueError("Missing pages outside the sample")
    for key, method in details:
        row = details[(key, method)]
        if key.startswith("first_") and row["n"] != row["pages"]:
            raise ValueError("Repeated first change on one page")
        if (
            row["trial"] + row["cells_gain"] - row["cells_loss"]
            != details[(key, "cells")]["trial"]
        ):
            raise ValueError("Inconsistent cells pair counts")
        if key == "all":
            overall = complete[method]
            if overall["trial"] - overall["one"] != row["trial"] - row["one"]:
                raise ValueError("Change outside the eligible cuts")
            if any(
                overall[k] != row["one_" + k] for k in ("gain", "loss", "up", "down")
            ):
                raise ValueError("Inconsistent all-cut article signs")


def prior(name: str, complete: dict[str, Row], details: Panel) -> None:
    """Compare with the independent primary audit, including unattested combinations."""
    data = lines(name, "")
    for line in data:
        if line == ["[count]"]:
            break
    next(data)
    cases = {
        line[0]: list(map(int, line[1:])) for line in (next(data) for _ in range(5))
    }
    pages, n, _, changed, one, answer, gain, loss, up, down, *_ = cases["all"]
    if list(complete["priority"].values()) != [
        n,
        pages,
        one,
        answer,
        answer,
        changed,
        gain,
        loss,
        up,
        down,
    ]:
        raise ValueError("Different all-cut primary counts")
    for label in ("author_new", "proposal_new", "outside_ending"):
        case = cases["proposal_outside_ending" if label == "outside_ending" else label]
        row = details[(label, "cells")]
        if (row["n"], row["one"], row["primary"]) != (case[3], case[7], case[6]):
            raise ValueError(f"Different novelty counts at {label}")


def sample(name: str, details: Panel) -> None:
    """Match every sampled ballot and every first-per-page corroboration control."""
    for part, prefix, outcome in (
        ("_agreement", "with_", "trial"),
        ("_stability", "vote_", "raw"),
    ):
        source = lines(name, part)
        header = next(source)
        scopes = (
            {"all": "sample", "first_all": "first_sample"}
            if part == "_agreement"
            else {"sample": "sample", "first": "first_sample"}
        )
        found = set()
        for row in source:
            if row[0] == "scope":
                break
            if row[0] not in scopes or not row[1].startswith(prefix):
                continue
            current = (scopes[row[0]], row[1].removeprefix(prefix))
            observed = dict(zip(header[2:], map(int, row[2:]), strict=True))
            record = details[current]
            if (record["n"], record["pages"], record[outcome]) != (
                observed["n"],
                observed["pages"],
                observed["control"],
            ):
                raise ValueError(f"Different measured sample for {current}")
            found.add(current)
        if len(found) != 2 * len(CHOICES):
            raise ValueError("Missing raw or corroborated sample measurement")


def verify(name: str) -> None:
    """Fail on any disagreement between results files."""
    full, details = tables(name)
    panel(full, details)
    prior(name, full, details)
    sample(name, details)
    print(name, len(full), "methods,", len(details), "conditional rows verified")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", choices=("pilot", "dev", "test"))
    verify(parser.parse_args().dataset)
