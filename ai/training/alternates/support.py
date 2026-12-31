"""Check whether suppressing one Mass can erase all a partner's evidence."""

from __future__ import annotations

import argparse
import subprocess
from typing import TYPE_CHECKING, NamedTuple

from ai.training.alternates.common import DATA, compile_scan

if TYPE_CHECKING:
    from ai.training.alternates.contrast import Pair


class Support(NamedTuple):
    """The last value removes all pairs containing the most repeated origin."""

    count: int
    distinct: int
    left: int

    def group(self, total: int) -> str:
        """Keep single-pair nominations separate from the dependence check."""
        if total != self.count:
            raise ValueError("Inconsistent aligned score")
        if total < 2:
            return "single_pair"
        return "survives" if self.left else "shared_origin"


def read() -> dict[Pair, Support]:
    """Read independently matched origin counts."""
    with (DATA / "open.support").open(encoding="ascii") as f:
        result = {}
        for line in f:
            x, y, *values = map(int, line.split())
            result[(x, y)] = Support(*values)
    return result


if __name__ == "__main__":
    argparse.ArgumentParser(description=__doc__).parse_args()
    subprocess.run([compile_scan("support"), DATA], check=True)
