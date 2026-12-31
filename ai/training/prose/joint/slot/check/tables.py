"""Match overlapping groups and sums of the new evidence checks to saved scores."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.prose.joint.slot.check.pilot import JOINT, WORK

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.joint.slot.check.replay import Sequence

type Key = tuple[str, str, str, str]


def rows(path: Path) -> list[list[str]]:
    """Read an audit table, excluding column labels."""
    return [s.split("\t") for s in path.read_text(encoding="ascii").splitlines()[1:]]


def same(records: dict[Key, Sequence], key: Key, expected: Sequence) -> None:
    """Confirm both the paired counts and the per-article comparisons."""
    if records[key] != expected:
        raise ValueError((key, records[key], expected))


def verify(name: str) -> None:
    """Require all common groups to use identical decisions and positions."""
    directory = JOINT / "slot" / name
    signed = {
        (r[0], r[1], r[2], r[3]): tuple(map(int, r[4:]))
        for r in rows(WORK / f"{name}.signed.tsv")
    }
    count = 0
    for r in rows(directory / "pairing.tsv"):
        if r[1] in {"all", "specific"} and (r[0], r[2]) != ("both", "letters"):
            same(signed, (r[0], r[1], r[2], r[3]), tuple(map(int, r[4:])))
            count += 1
    for r in rows(directory / "pairs.tsv"):
        if r[0] != "1" or r[1] != "other" or r[3] not in {"donor", "combined"}:
            continue
        if r[2] in {"issued", "first", "clear", "letters", "new_xq", "new_distance"}:
            test = "new_distance" if r[2] == "new_distance" else "all"
            scope = r[2] if r[2] not in {"issued", "new_distance"} else "all"
            same(signed, ("other", test, scope, r[3]), tuple(map(int, r[4:13])))
            count += 1
    for (method, group, scope, base), total in signed.items():
        if method == "both" or group != "all" or scope == "first":
            continue
        for parts in (
            ("nearest_missing", "primary_missing", "primary_supported", "continuous"),
            ("all_signed", "signed_missing"),
        ):
            values = [signed.get((method, k, scope, base), (0,) * 9) for k in parts]
            combined = tuple(sum(v[i] for v in values) for i in (0, 2, 3, 4, 5, 6))
            expected = tuple(total[i] for i in (0, 2, 3, 4, 5, 6))
            if combined != expected:
                raise ValueError((method, scope, base, combined, expected))
    print(count, "shared rows matched and disjoint events sum to their totals")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("partition", choices=("pilot", "dev", "test"))
    verify(parser.parse_args().partition)
