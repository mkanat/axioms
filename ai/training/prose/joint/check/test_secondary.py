# ruff: file-ignore[pytest-unittest-assertion]
"""Exercise every stronger-fallback comparison with a short independent fixture."""

from __future__ import annotations

import subprocess
import unittest
from collections import Counter
from pathlib import Path
from struct import pack
from tempfile import TemporaryDirectory

from ai.training.prose.joint.check.collect import PRIMARY
from ai.training.prose.joint.check.confirm import SILENT
from ai.training.prose.joint.check.replay import SCRATCH
from ai.training.prose.joint.check.secondary import GROUP, build, read

PAGE = [0] * 5 + [1] * 3 + [2] * 2
AUTHOR = [2, 3, 0, 5, 0, 7, 8, 0, 2, 0]
ONE = [3, 3, 4, 5, 0, 9, 8, 9, 1, SILENT]
BASE = {2: 0, 6: 4, 8: 2, 9: SILENT}
PRIMARY_WORDS = {0: 2, 1: 1, 2: 0, 3: 4, 5: 7, 6: 6, 7: 0, 9: 0}
RETAINED = {"cells": {0, 1, 2, 3, 6, 7}, "nearest": {0, 2, 5, 6, 9}}
CONTROL: dict[str, dict[int, int]] = {
    "rare_next": {},
    "gap_next": {1: 4, 6: 8},
    "next": {0: 2, 9: 0},
}


def scopes() -> dict[str, set[int]]:
    """Represent all groups by sets of eligible indices, leaving ties in page order."""
    changes = set(PRIMARY_WORDS)
    clear = {0, 1, 2, 5, 6, 7}
    alpha = {i for i, y in enumerate(AUTHOR) if y}
    groups = {
        "changes": changes,
        "clear_changes": clear & changes,
        "outside": {5, 6, 7},
        "sample": {0, 1, 9},
        "absent": {0, 3, 6},
        "clear_absent": {0, 6},
        "outside_clear_absent": {6},
        "lexical": {6},
    }
    for k, rows in list(groups.items()):
        first = {PAGE[i]: i for i in sorted(rows, reverse=True)}
        groups["first_" + k] = set(first.values())
    return {
        "all": set(range(10)),
        "alpha": alpha,
        "clear": clear,
        "clear_alpha": clear & alpha,
        **groups,
    }


def replies() -> dict[str, list[int]]:
    """Merge sparse decisions with explicit silences and real End positions."""
    literal = ONE.copy()
    for i, y in BASE.items():
        literal[i] = y
    choices = {"literal": literal}
    for name, issued in {**CONTROL, "primary": PRIMARY_WORDS}.items():
        choices[name] = literal.copy()
        for i, y in issued.items():
            choices[name][i] = y
    for name, kept in RETAINED.items():
        for prefix, fallback in (("old_", ONE), ("", literal)):
            choices[prefix + name] = [
                PRIMARY_WORDS[i] if i in kept else y for i, y in enumerate(fallback)
            ]
    return choices


def ledger(path: Path, words: dict[int, int]) -> None:
    """Write replies of at most one word and End."""
    with path.open("wb") as file:
        for i, y in sorted(words.items()):
            file.write(PRIMARY.pack(i, y, *([SILENT if y == SILENT else 0] * 5)))


def fixture(root: Path) -> None:
    """Use a repeated article, two kinds of exposure and a wholly empty ledger."""
    for folder in ("unit", "joint", "literal", "overlap"):
        (root / folder).mkdir()
    (root / "unit/text").write_bytes(
        pack("<16I", 0, 0, 1, 2, 3, 0, 4, 5, 0, 6, 7, 8, 0, 1, 2, 0)
    )
    (root / "unit/starts").write_bytes(pack("<5I", 2, 6, 9, 13, 16))
    (root / "unit/pages").write_bytes(pack("<4I", 0, 0, 1, 2))
    (root / "unit/letters").write_bytes(bytes([0] + [1] * 9))
    (root / "overlap/unit.rows").write_bytes(pack("<8I", 0, 0, 4, 0, 0, 0, 0, 5))
    (root / "original").write_bytes(pack("<10I", *ONE))
    ledger(root / "literal/unit.strong_next", BASE)
    for name, decisions in {**CONTROL, "primary": PRIMARY_WORDS}.items():
        ledger(root / "joint" / ("unit." + name), decisions)
    for name, kept in RETAINED.items():
        ledger(root / ("with_" + name), {i: PRIMARY_WORDS[i] for i in kept})
    groups = scopes()
    bits = ("clear", "absent", "outside", "sample", "lexical")
    with (root / "strong_groups").open("wb") as out:
        for i, y in PRIMARY_WORDS.items():
            flags = [i in groups[k] for k in bits] + [
                i in RETAINED[m] for m in ("cells", "nearest")
            ]
            mask = 128 + sum(v << j for j, v in enumerate(flags))
            out.write(GROUP.pack(i, PAGE[i], AUTHOR[i], ONE[i], y, mask))


class Secondary(unittest.TestCase):
    """Require all counts to match the original first words, including page ties."""

    def test_all(self) -> None:
        """Check the paired results, then remove a required agreement."""
        SCRATCH.mkdir(exist_ok=True, parents=True)
        with TemporaryDirectory(dir=SCRATCH) as folder:
            root = Path(folder)
            fixture(root)
            command = [build(root), root, root, "unit"]
            rows = read(subprocess.check_output(command, text=True))
            ledger(root / "with_cells", {})
            self.assertNotEqual(subprocess.call(command, stderr=subprocess.DEVNULL), 0)
        groups, answers = scopes(), replies()
        for (scope, check, control), row in rows.items():
            which = groups[scope]
            kept = which & RETAINED[check]
            left, right = answers[check], answers[control]
            gain = {i for i in which if left[i] == AUTHOR[i]}
            loss = {i for i in which if right[i] == AUTHOR[i]}
            pages = Counter(PAGE[i] for i in gain)
            pages.subtract(PAGE[i] for i in loss)
            self.assertEqual(
                list(row.values()),
                [
                    len(which),
                    len({PAGE[i] for i in which}),
                    len(which & PRIMARY_WORDS.keys()),
                    len(kept),
                    sum(left[i] == answers["literal"][i] for i in kept),
                    len(gain),
                    len(loss),
                    sum(left[i] != right[i] for i in which),
                    len(gain - loss),
                    len(loss - gain),
                    sum(x > 0 for x in pages.values()),
                    sum(x < 0 for x in pages.values()),
                ],
            )
