"""Compare the same primary changes to the selected replies, without training reads."""

from __future__ import annotations

import argparse
import subprocess
from struct import Struct
from typing import TYPE_CHECKING

from ai.training.prose.joint.check.collect import Corpus
from ai.training.prose.joint.check.confirm import NEAREST, Scoring
from ai.training.prose.joint.check.distinct import eligible
from ai.training.prose.joint.check.replay import HERE
from ai.training.prose.joint.check.verify import lines, tables
from ai.training.prose.joint.check.verify_distinct import screen

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.joint.check.verify import Row

GROUP = Struct("<6I")
type Results = dict[tuple[str, str, str], Row]


def groups(source: Corpus) -> None:
    """Recover the frozen comparison groups after both sets of replies are filed."""
    cases = Scoring(source)
    with (source.work / "strong_groups").open("wb") as out:
        for cut, labels in cases.changes():
            r = cut.record
            mask = 128
            for bit, label in enumerate(
                ("clear", "both_absent", "other_pages", "sample")
            ):
                mask |= (label in labels) << bit
            mask |= ("other_letters" in eligible(cut, cases, labels)) << 4
            mask |= r.agrees << 5
            mask |= (r.chosen == r.offered[NEAREST]) << 6
            out.write(
                GROUP.pack(r.number, cut.page, cut.actual, cut.old, r.chosen, mask)
            )


def build(path: Path) -> Path:
    """Build the streaming scorer with no training dependencies."""
    binary = path / "secondary"
    subprocess.run(
        [
            "g++",
            "-std=c++20",
            "-Wall",
            "-Wextra",
            "-Werror",
            "-O3",
            HERE / "secondary.cpp",
            "-o",
            binary,
        ],
        check=True,
    )
    return binary


def read(output: str) -> Results:
    """Check arithmetic and ordering-independent identities in every comparison."""
    records: Results = {}
    it = iter(output.splitlines())
    header = next(it).split()
    for line in it:
        scope, method, control, *values = line.split()
        key = scope, method, control
        r = dict(zip(header[3:], map(int, values), strict=True))
        if key in records or min(r.values()) < 0:
            raise ValueError(f"Invalid comparison {key}")
        if not (
            r["n"] >= r["primary"] >= r["kept"] >= r["same"]
            and r["confirmed"] - r["rival"] == r["gain"] - r["loss"]
            and r["n"] >= r["different"] >= r["gain"] + r["loss"]
            and r["pages"] >= r["up"] + r["down"]
        ):
            raise ValueError(f"Inconsistent pair at {key}")
        if scope.startswith("first_") and (
            r["pages"] != r["n"] or r["gain"] != r["up"] or r["loss"] != r["down"]
        ):
            raise ValueError("More than one first change")
        records[key] = r
    if len(records) != 260:
        raise ValueError("Required thirteen comparisons on twenty groups")
    return records


def original(name: str, entries: Results, method: str) -> None:
    """Preserve every original agreement and its exact count with One as fallback."""
    full, details = tables(name)
    subsets = screen(name)
    ref = full[method]
    prior = entries[("all", method, "old_" + method)]
    if (prior["n"], prior["pages"], prior["kept"], prior["rival"]) != (
        ref["cuts"],
        ref["pages"],
        ref["kept"],
        ref["trial"],
    ):
        raise ValueError(f"Changed {method} decision on all openings")
    for prefix in ("", "first_"):
        sample = details[(prefix + "sample", method)]
        prior = entries[(prefix + "sample", method, "old_" + method)]
        if sample["trial"] != prior["rival"] or sample["kept"] != prior["kept"]:
            raise ValueError("Different sample decisions")
        for group, scope in (
            ("changes", "all"),
            ("outside", "other_all"),
            ("clear_changes", "clear"),
            ("absent", "absent"),
            ("clear_absent", "clear_absent"),
            ("outside_clear_absent", "other_clear_absent"),
            ("lexical", "other_letters"),
        ):
            previous = subsets[(prefix + scope, "all")]
            prior = entries[(prefix + group, method, "old_" + method)]
            if (prior["n"], prior["pages"], prior["kept"], prior["rival"]) != (
                previous["n"],
                previous["pages"],
                previous[method + "_kept"],
                previous[method],
            ):
                raise ValueError(f"Changed earlier membership at {prefix}{group}")


def verify(name: str, entries: Results) -> None:
    """Compare both original confirmations and independently measured stronger replies."""
    for method in ("cells", "nearest"):
        original(name, entries, method)
    data = lines(name, "_strong")
    header = next(data)
    seen = set()
    for sample, key, *fields in data:
        if key == "keep_joint":
            continue
        control = "primary" if key == "policy_primary" else key
        scope = "sample" if sample == "sample" else "first_sample"
        ref = dict(zip(header[2:], map(int, fields), strict=True))
        for method in ("cells", "nearest"):
            r = entries[(scope, method, control)]
            if (r["n"], r["pages"], r["rival"]) != (
                ref["n"],
                ref["pages"],
                ref["control"],
            ):
                raise ValueError(f"Different sample control at {scope} {control}")
        seen.add((scope, control))
    if len(seen) != 10:
        raise ValueError("Missing previous sample comparison")


def report(source: Corpus) -> None:
    """Check the independent results before publishing any secondary counts."""
    groups(source)
    output = subprocess.check_output(
        [build(source.work), source.prose, source.work, source.split], text=True
    )
    verify(source.split, read(output))
    print(output, end="")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", choices=("dev", "test"))
    report(Corpus(parser.parse_args().dataset))
