"""Check matched controls on complete and incomplete synthetic occupancies."""

# ruff: file-ignore[pytest-unittest-assertion]

from __future__ import annotations

import unittest
from array import array
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.prose.overlap.collections.report import ACROSS
from ai.training.prose.overlap.collections.run import CROSS, WITNESS
from ai.training.prose.overlap.pairs.audit import FIELDS
from ai.training.prose.overlap.replies.exposure import Ledger
from ai.training.prose.overlap.replies.joint.mobility.frequency import Control
from ai.training.prose.overlap.replies.joint.mobility.report import (
    PAIRS,
    REQUEST,
    trials,
)
from ai.training.prose.overlap.replies.joint.report import WIDE, WORD
from ai.training.prose.overlap.replies.joint.run import META


def fixture(path: Path, signs: int) -> None:
    """Provide all queried triples, with movement only in the first proposal."""
    (path / "groups").write_bytes(META.pack(0, 0, 4, 1, 1, 0, 1, 1, 1, 0, 1, 0))
    (path / "cross.cells").write_bytes(WIDE.pack(ACROSS.first) * 2)
    (path / "orders.cells").write_bytes(WORD.pack(0) * 2)
    with (path / "cross").open("wb") as rows, (path / "witnesses").open("wb") as sites:
        for candidate in (6, 7):
            row = (1, 2, 3, 4, 5, candidate, 9, 10, 11, 12)
            rows.write(CROSS.pack(*row))
            for i, (a, b) in enumerate(PAIRS):
                offsets = 1023 if candidate == 6 else REQUEST[i]
                observed = tuple(2 if offsets & (1 << j) else 0 for j in range(10))
                sites.write(WITNESS.pack(row[a], row[b], candidate, *observed))
    for name in ("emitted.cells", "one_whole.cells"):
        (path / name).write_bytes(FIELDS.pack(*([signs] * 30)))


class Frequency(unittest.TestCase):
    """Keep count, order and saturation independently variable."""

    def test_direction(self) -> None:
        """The issued Mass always moves farther, whether more common or less."""
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            methods = [(Ledger("trial", folder, "one_whole"), folder)]
            for signs, first, second in product((31, 1023), (1, 2), (1, 2)):
                fixture(folder, signs)
                counts = array("I", [0] * 7 + [first, first + second])
                study = Control(methods, folder, memoryview(counts))
                [item] = list(trials(folder))
                study.add(item)
                extent = "saturated" if signs == 1023 else "incomplete"
                common = (
                    "equal" if first == second else "issued" if first == 2 else "rival"
                )
                for panel in ("all", "strict"):
                    for condition in (extent, "frequent_" + common):
                        label = panel + "_" + condition
                        counts_at = study.rows[("trial", label, "issued")]
                        self.assertEqual((counts_at.n, counts_at.shared), (1, 10))
                        for result in counts_at.rows:
                            self.assertEqual(result.size, [1, 0, 0])
                            self.assertEqual(result.fixed, [0, 0, 1])
                            self.assertEqual(result.relation, [0, 0, 1, 0])
                            self.assertEqual(
                                (result.a, result.b, result.sites), (20, 0, 20)
                            )
