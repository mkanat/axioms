"""Compare every variable-width ballot and every retained address to raw pilot rows."""

from __future__ import annotations

from collections import Counter
from struct import Struct
from typing import TYPE_CHECKING

from ai.training.prose.joint.gap.check.panels import Pilot
from ai.training.prose.joint.gap.check.replay import DECISION, GAP, LONGEST, SITE

from .align import LABELS, search

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.joint.gap.check.replay import Evidence

    from .align import Result

SPACING = GAP.parent / "spacing"
HEADER = Struct("<4I")
ROW = HEADER.size + len(LABELS) * DECISION.size


class Output:
    """Read successive records, checking header and witness bookkeeping."""

    def __init__(self, path: Path) -> None:
        """Keep only the small pilot or generated example ledgers in memory."""
        self.rows = (path / "rows").read_bytes()
        self.sites = (path / "sites").read_bytes()
        self.stats: Counter[str] = Counter()
        self.current = 0
        self.cursor = 0

    def compare(self, i: int, source: Evidence, expected: Result) -> None:
        """Require a byte-identical prediction and list of maximal sites."""
        k, visits, groups = expected
        n = sum(len(s) for s in groups[:3])
        offset = self.current * ROW
        if HEADER.unpack_from(self.rows, offset) != (i, k, visits, n):
            raise ValueError(f"Changed header at {i}")
        offset += HEADER.size
        for label, decision in zip(LABELS, expected.choices(source), strict=True):
            row = DECISION.unpack_from(self.rows, offset)
            if row != decision:
                raise ValueError(
                    f"Wrong {label} at {i}. Expected {decision}, got {row}"
                )
            offset += DECISION.size
            if decision.n:
                self.stats[label] += 1
                self.stats["whole_ties"] += bool(decision.flags & 1)
                self.stats["first_ties"] += bool(decision.flags & 4)
                self.stats["first_end"] += not source.reply(decision.column)[0]
        for group in groups[:3]:
            for site in group:
                actual = SITE.unpack_from(self.sites, self.cursor)
                if actual != site:
                    raise ValueError(
                        f"Wrong witness at {i}. Expected {site}, got {actual}"
                    )
                self.cursor += SITE.size
                self.stats["above_32"] += site.length - 1 > LONGEST
        self.stats["visits"] += visits
        self.stats["searched"] += bool(k)
        self.stats["sites"] += n
        self.current += 1

    def finish(self) -> None:
        """Reject trailing records and print comparison counts."""
        if self.cursor != len(self.sites) or self.current * ROW != len(self.rows):
            raise ValueError("Unconsumed decisions or witnesses")
        print("cuts", self.current)
        for key, count in sorted(self.stats.items()):
            print(key, count)


def replay() -> None:
    """Recreate all pilot decisions directly from the original paragraphs."""
    source = Pilot()
    data = Output(SPACING / "pilot")
    i = 0
    for _, words in source.dev:
        for cut in range(1, len(words) + 1):
            prompt = words[:cut]
            w = source.width(prompt)
            data.compare(i, source, search(source, prompt, w, data.stats))
            i += 1
    data.finish()


if __name__ == "__main__":
    replay()
